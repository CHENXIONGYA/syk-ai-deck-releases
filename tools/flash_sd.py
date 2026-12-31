#!/usr/bin/env python3
"""Stream an Allwinner IMAGEWTY firmware (.img) directly to an SD block device.

Pure-Python 3 single-file replacement for flash_sd.sh with no openixcli or Bash
dependency. Parses IMAGEWTY v1/v2/v3 headers directly and writes the SD Startup
Card (Boot Card) layout without creating a temporary unpack directory.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import fcntl
import os
import shutil
import stat
import struct
import subprocess
import sys
import time
from typing import Callable, Dict, List, Optional, Set, Tuple
import zlib

SECTOR = 512
CHUNK_SIZE = 2 * 1024 * 1024
SPARSE_MAGIC = 0xED26FF3A

HEADER_SIZE = 0x400
IMAGEWTY_MAGIC = b"IMAGEWTY"
SUPPORTED_HEADER_VERSIONS = (0x0100, 0x0200, 0x0300)

MIN_DEV_BYTES = 2 * 1024 * 1024 * 1024
MAX_DEV_BYTES = 34 * 1024 * 1024 * 1024

INVALID_FILENAME_CHARS = frozenset(' "*/:<>?\\|')
VIRTUAL_DISK_PREFIXES = ("loop", "ram", "zram", "dm-", "md", "sr", "fd")
BLKRRPART = 0x125F


@dataclass(frozen=True)
class ImageEntry:
    index: int
    maintype: str
    subtype: str
    raw_name: str
    filename: str
    stored_length: int
    original_length: int
    offset: int


def sanitize_filename(name: str) -> str:
    """Match openixcli's filename sanitization."""
    start = 0
    end = len(name)
    while start < end and (name[start] == "." or name[start].isspace()):
        start += 1
    while end > start and (name[end - 1] == "." or name[end - 1].isspace()):
        end -= 1

    trimmed = name[start:end]
    out: List[str] = []
    for ch in trimmed:
        code = ord(ch)
        if ch in INVALID_FILENAME_CHARS or code < 0x20 or 0x7F <= code <= 0x9F:
            out.append("_")
        else:
            out.append(ch)

    result = "".join(out)
    return result if result else "unnamed.bin"


class ImageWty:
    """Parser for unencrypted Allwinner IMAGEWTY (v1/v2/v3) firmware images."""

    def __init__(self, path: str, header_version: int, file_size: int, entries: List[ImageEntry]):
        self.path = path
        self.header_version = header_version
        self.file_size = file_size
        self.entries = entries

        self.by_sanitized: Dict[str, ImageEntry] = {}
        self.by_basename: Dict[str, ImageEntry] = {}
        self.by_lower: Dict[str, ImageEntry] = {}
        self.by_subtype: Dict[str, ImageEntry] = {}

        # Later entries overwrite earlier ones, matching openixcli unpack behavior.
        for entry in entries:
            self.by_sanitized[entry.filename] = entry
            self.by_lower[entry.filename.lower()] = entry
            base = os.path.basename(entry.raw_name.replace("\\", "/"))
            if base:
                self.by_basename[base] = entry
                self.by_lower[base.lower()] = entry
            if entry.subtype:
                self.by_subtype[entry.subtype] = entry

    @classmethod
    def open(cls, path: str) -> "ImageWty":
        with open(path, "rb") as fp:
            fp.seek(0, os.SEEK_END)
            file_size = fp.tell()
            if file_size < HEADER_SIZE:
                raise RuntimeError(
                    f"Firmware file too small ({file_size} bytes); expected at least {HEADER_SIZE} bytes."
                )

            fp.seek(0, os.SEEK_SET)
            hdr = fp.read(HEADER_SIZE)
            if len(hdr) < HEADER_SIZE:
                raise RuntimeError("Failed to read IMAGEWTY header.")

            magic = hdr[0:8]
            if magic != IMAGEWTY_MAGIC:
                raise RuntimeError(
                    f"Invalid magic {magic!r}: expected b'IMAGEWTY'. "
                    "Encrypted IMAGEWTY firmware is not supported."
                )

            header_version = struct.unpack_from("<I", hdr, 0x08)[0]
            if header_version not in SUPPORTED_HEADER_VERSIONS:
                raise RuntimeError(f"Unsupported IMAGEWTY header version: 0x{header_version:04x}")

            num_files_off = 0x3C if header_version == 0x0300 else 0x38
            num_files = struct.unpack_from("<I", hdr, num_files_off)[0]

            table_end = HEADER_SIZE + num_files * HEADER_SIZE
            if file_size < table_end:
                raise RuntimeError(
                    f"Firmware file truncated: {num_files} entries require {table_end} bytes, "
                    f"but file is only {file_size} bytes."
                )

            entries: List[ImageEntry] = []
            for idx in range(num_files):
                fhdr = fp.read(HEADER_SIZE)
                if len(fhdr) < HEADER_SIZE:
                    raise RuntimeError(f"Truncated IMAGEWTY file header at index {idx}.")

                maintype = fhdr[0x08:0x10].split(b"\x00", 1)[0].decode("utf-8", errors="replace").strip()
                subtype = fhdr[0x10:0x20].split(b"\x00", 1)[0].decode("utf-8", errors="replace").strip()

                if header_version == 0x0300:
                    raw_name = fhdr[0x24:0x124].split(b"\x00", 1)[0].decode("utf-8", errors="replace")
                    stored_length, original_length, offset = struct.unpack_from("<QQQ", fhdr, 0x124)
                else:
                    stored_length, original_length, offset = struct.unpack_from("<III", fhdr, 0x24)
                    raw_name = fhdr[0x34:0x134].split(b"\x00", 1)[0].decode("utf-8", errors="replace")

                filename = sanitize_filename(raw_name)
                entries.append(
                    ImageEntry(
                        index=idx,
                        maintype=maintype,
                        subtype=subtype,
                        raw_name=raw_name,
                        filename=filename,
                        stored_length=stored_length,
                        original_length=original_length,
                        offset=offset,
                    )
                )

        return cls(path=path, header_version=header_version, file_size=file_size, entries=entries)

    def find_file(self, name: str, fallback_subtype: Optional[str] = None) -> Optional[ImageEntry]:
        entry = self.by_sanitized.get(name)
        if entry is not None:
            return entry

        sanitized = sanitize_filename(name)
        entry = self.by_sanitized.get(sanitized)
        if entry is not None:
            return entry

        base = os.path.basename(name.replace("\\", "/"))
        if base:
            entry = self.by_basename.get(base)
            if entry is not None:
                return entry

        entry = self.by_lower.get(name.lower())
        if entry is not None:
            return entry

        if fallback_subtype:
            return self.by_subtype.get(fallback_subtype)

        return None

    def validate_entry_bounds(self, entry: ImageEntry) -> None:
        end = entry.offset + entry.original_length
        if entry.offset < 0 or entry.original_length < 0 or end > self.file_size:
            raise RuntimeError(
                f"Entry '{entry.filename}' out of bounds: offset={entry.offset}, "
                f"length={entry.original_length}, firmware_size={self.file_size}"
            )

    def read_bytes(self, fp, entry: ImageEntry) -> bytes:
        self.validate_entry_bounds(entry)
        fp.seek(entry.offset, os.SEEK_SET)
        data = fp.read(entry.original_length)
        if len(data) != entry.original_length:
            raise RuntimeError(
                f"Short read for entry '{entry.filename}': expected {entry.original_length}, got {len(data)}"
            )
        return data


def parse_cardscript(text: str) -> Tuple[int, int, int]:
    boot0_start = 16
    bootpkg_start = 32800
    logic_offset = 40960
    if not text:
        return boot0_start, bootpkg_start, logic_offset

    section: Optional[str] = None
    cur: Dict[str, str] = {}

    def flush(sec: Optional[str], vals: Dict[str, str]) -> None:
        nonlocal boot0_start, bootpkg_start, logic_offset
        if not sec or not vals:
            return
        if sec == "card_boot" and "start" in vals:
            logic_offset = int(vals["start"], 0)
        elif vals.get("sub") == "1234567890BOOT_0" and "start" in vals:
            boot0_start = int(vals["start"], 0)
        elif vals.get("sub") == "BOOTPKG-00000000" and "start" in vals:
            bootpkg_start = int(vals["start"], 0)

    for raw in text.splitlines():
        line = raw.split(";", 1)[0].strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            flush(section, cur)
            section = line[1:-1].strip().lower()
            cur = {}
        elif "=" in line and section:
            k, v = line.split("=", 1)
            cur[k.strip().lower()] = v.strip().strip('"')
    flush(section, cur)
    return boot0_start, bootpkg_start, logic_offset


def parse_sys_partition(text: str) -> Dict[str, str]:
    mapping: Dict[str, str] = {}
    if not text:
        return mapping

    in_parts = False
    cur: Dict[str, str] = {}

    def flush(vals: Dict[str, str]) -> None:
        name = vals.get("name")
        dl = vals.get("downloadfile")
        if name and dl:
            mapping[name] = dl

    for raw in text.splitlines():
        line = raw.split(";", 1)[0].strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            sec = line[1:-1].strip().lower()
            if sec == "partition_start":
                in_parts = True
                cur = {}
            elif sec == "partition" and in_parts:
                flush(cur)
                cur = {}
        elif "=" in line and in_parts:
            k, v = line.split("=", 1)
            cur[k.strip().lower()] = v.strip().strip('"')
    if in_parts:
        flush(cur)
    return mapping


def parse_sunxi_gpt(raw: bytes) -> dict:
    if len(raw) < 1024:
        raise RuntimeError(f"sunxi_gpt.fex too small: {len(raw)} bytes")

    hdr = bytearray(raw[512 : 512 + 92])
    sig, rev, hdr_sz, _, _, cur_lba, bak_lba, first_lba, last_lba = struct.unpack_from(
        "<8sIIIIQQQQ", hdr, 0
    )
    if sig != b"EFI PART":
        raise RuntimeError(f"Invalid GPT signature in sunxi_gpt.fex: {sig!r}")
    disk_guid = bytes(hdr[56:72])
    part_lba, num_parts, part_sz, _ = struct.unpack_from("<QIII", hdr, 72)

    parts = []
    for i in range(num_parts):
        off = 1024 + i * part_sz
        if off + part_sz > len(raw):
            break
        ent = bytearray(raw[off : off + part_sz])
        if ent[:16] == b"\x00" * 16:
            continue
        start_lba, end_lba, attrs = struct.unpack_from("<QQQ", ent, 32)
        name = ent[56:128].decode("utf-16le", errors="ignore").rstrip("\x00")
        parts.append(
            {
                "index": i,
                "raw": ent,
                "name": name,
                "start_lba": start_lba,
                "end_lba": end_lba,
                "attrs": attrs,
            }
        )
    return {
        "header_template": hdr,
        "hdr_sz": hdr_sz,
        "first_lba": first_lba,
        "disk_guid": disk_guid,
        "num_parts": num_parts,
        "part_sz": part_sz,
        "parts": parts,
    }


def make_protective_mbr(total_sectors: int) -> bytes:
    mbr = bytearray(512)
    lba_len = min(total_sectors - 1, 0xFFFFFFFF)
    struct.pack_into(
        "<B3sB3sII", mbr, 446, 0x00, b"\x00\x02\x00", 0xEE, b"\xFF\xFF\xFF", 1, lba_len
    )
    mbr[510] = 0x55
    mbr[511] = 0xAA
    return bytes(mbr)


def build_gpt_pair(
    gpt_info: dict, total_sectors: int, shift_sectors: int, extend_last_to: int
) -> Tuple[bytes, bytes, int, int]:
    num_parts = gpt_info["num_parts"]
    part_sz = gpt_info["part_sz"]
    hdr_sz = gpt_info["hdr_sz"]
    entry_bytes_len = num_parts * part_sz
    entry_sectors = (entry_bytes_len + SECTOR - 1) // SECTOR
    entries_buf = bytearray(entry_sectors * SECTOR)

    parts = gpt_info["parts"]
    for idx, p in enumerate(parts):
        ent = bytearray(p["raw"])
        s_lba = p["start_lba"] + shift_sectors
        if idx == len(parts) - 1 and extend_last_to >= s_lba:
            e_lba = extend_last_to
        else:
            e_lba = p["end_lba"] + shift_sectors
        struct.pack_into("<QQ", ent, 32, s_lba, e_lba)
        off = idx * part_sz
        entries_buf[off : off + part_sz] = ent

    entries_crc = zlib.crc32(entries_buf[:entry_bytes_len]) & 0xFFFFFFFF
    backup_lba = total_sectors - 1
    backup_entries_lba = backup_lba - entry_sectors
    last_usable = backup_entries_lba - 1
    first_usable = gpt_info["first_lba"] + shift_sectors

    def pack_header(my_lba: int, alt_lba: int, ent_lba: int) -> bytes:
        hdr = bytearray(SECTOR)
        hdr[:hdr_sz] = gpt_info["header_template"][:hdr_sz]
        struct.pack_into("<I", hdr, 16, 0)
        struct.pack_into("<QQQQ", hdr, 24, my_lba, alt_lba, first_usable, last_usable)
        struct.pack_into("<QIII", hdr, 72, ent_lba, num_parts, part_sz, entries_crc)
        hcrc = zlib.crc32(hdr[:hdr_sz]) & 0xFFFFFFFF
        struct.pack_into("<I", hdr, 16, hcrc)
        return bytes(hdr)

    primary_hdr = pack_header(1, backup_lba, 2)
    backup_hdr = pack_header(backup_lba, 1, backup_entries_lba)
    pmbr = make_protective_mbr(total_sectors)
    primary_blob = pmbr + primary_hdr + bytes(entries_buf)
    backup_blob = bytes(entries_buf) + backup_hdr
    return primary_blob, backup_blob, backup_entries_lba, entry_sectors


def sparse_expanded_size(fp, entry: ImageEntry) -> Optional[int]:
    if entry.original_length < 28:
        return None
    fp.seek(entry.offset, os.SEEK_SET)
    hdr = fp.read(28)
    if len(hdr) < 28:
        return None
    magic, maj, _minv, f_hdr_sz, c_hdr_sz, blk_sz, total_blks, _total_chunks, _ = struct.unpack(
        "<IHHHHIIII", hdr
    )
    if (
        magic != SPARSE_MAGIC
        or maj != 1
        or f_hdr_sz < 28
        or f_hdr_sz > entry.original_length
        or c_hdr_sz < 12
        or blk_sz == 0
    ):
        return None
    return blk_sz * total_blks


def prepare_flash_plan(image: ImageWty, img_fp, dev_bytes: int) -> dict:
    cardscript_entry = image.find_file("cardscript.fex")
    cardscript_text = (
        image.read_bytes(img_fp, cardscript_entry).decode("utf-8", errors="replace")
        if cardscript_entry is not None
        else ""
    )
    boot0_start, bootpkg_start, logic_offset = parse_cardscript(cardscript_text)

    sys_part_entry = image.find_file("sys_partition.fex")
    sys_part_text = (
        image.read_bytes(img_fp, sys_part_entry).decode("utf-8", errors="replace")
        if sys_part_entry is not None
        else ""
    )
    part_files = parse_sys_partition(sys_part_text)

    gpt_entry = image.find_file("sunxi_gpt.fex", fallback_subtype="1234567890___GPT")
    if gpt_entry is None:
        raise RuntimeError("sunxi_gpt.fex not found in firmware image.")
    gpt_info = parse_sunxi_gpt(image.read_bytes(img_fp, gpt_entry))

    disk_sectors = dev_bytes // SECTOR
    logical_disk_sectors = disk_sectors - logic_offset
    if logical_disk_sectors <= 4096:
        raise RuntimeError(f"Disk too small for logic_offset={logic_offset}")

    entry_sectors = (gpt_info["num_parts"] * gpt_info["part_sz"] + SECTOR - 1) // SECTOR
    if 2 + entry_sectors > boot0_start:
        raise RuntimeError(
            f"GPT entries ({2 + entry_sectors} sectors) overlap boot0_start={boot0_start}"
        )

    phys_last_usable = disk_sectors - 1 - entry_sectors - 1
    phys_primary, phys_backup, phys_bak_ent_lba, _ = build_gpt_pair(
        gpt_info, disk_sectors, logic_offset, phys_last_usable
    )

    log_last_usable = logical_disk_sectors - 1 - entry_sectors - 1
    log_primary, _, _, _ = build_gpt_pair(
        gpt_info, logical_disk_sectors, 0, log_last_usable
    )

    boot0_entry = image.find_file("boot0_sdcard.fex", fallback_subtype="1234567890BOOT_0")
    if boot0_entry is None:
        raise RuntimeError("boot0_sdcard.fex not found in firmware image.")

    bootpkg_entry = image.find_file("boot_package.fex")
    if bootpkg_entry is None:
        bootpkg_entry = image.find_file("u-boot.fex", fallback_subtype="BOOTPKG-00000000")
    if bootpkg_entry is None:
        raise RuntimeError("boot_package.fex / u-boot.fex not found in firmware image.")

    boot0_data = image.read_bytes(img_fp, boot0_entry)
    bootpkg_data = image.read_bytes(img_fp, bootpkg_entry)

    write_jobs: List[Tuple[str, int, ImageEntry, int, bool]] = []
    total_bytes = (
        len(phys_primary)
        + len(phys_backup)
        + len(log_primary)
        + len(boot0_data) * 2
        + len(bootpkg_data) * 2
    )
    for p in gpt_info["parts"]:
        dl = part_files.get(p["name"])
        if not dl:
            continue
        entry = image.find_file(dl)
        if entry is None:
            print(f"Warning: partition file missing for {p['name']}: {dl}", file=sys.stderr)
            continue
        image.validate_entry_bounds(entry)
        exp = sparse_expanded_size(img_fp, entry)
        psize = exp if exp is not None else entry.original_length
        max_bytes = (p["end_lba"] - p["start_lba"] + 1) * SECTOR
        if psize > max_bytes:
            raise RuntimeError(
                f"Partition {p['name']} payload ({psize}) > partition size ({max_bytes})"
            )
        phys_sec = logic_offset + p["start_lba"]
        write_jobs.append((p["name"], phys_sec, entry, psize, exp is not None))
        total_bytes += psize

    return {
        "boot0_start": boot0_start,
        "bootpkg_start": bootpkg_start,
        "logic_offset": logic_offset,
        "phys_primary": phys_primary,
        "phys_backup": phys_backup,
        "phys_bak_ent_lba": phys_bak_ent_lba,
        "log_primary": log_primary,
        "boot0_data": boot0_data,
        "bootpkg_data": bootpkg_data,
        "write_jobs": write_jobs,
        "total_bytes": total_bytes,
    }


def write_view(
    fd: int, data: bytes | memoryview, progress_cb: Optional[Callable[[int], None]] = None
) -> None:
    view = data if isinstance(data, memoryview) else memoryview(data)
    pos = 0
    total = len(view)
    while pos < total:
        n = os.write(fd, view[pos:])
        if n <= 0:
            raise OSError("Short write to device")
        pos += n
        if progress_cb is not None:
            progress_cb(n)


def write_all(
    fd: int,
    offset: int,
    data: bytes | memoryview,
    progress_cb: Optional[Callable[[int], None]] = None,
) -> None:
    os.lseek(fd, offset, os.SEEK_SET)
    write_view(fd, data, progress_cb)


def stream_entry_to_dev(
    img_fp,
    dst_fd: int,
    dst_offset: int,
    entry: ImageEntry,
    progress_cb: Optional[Callable[[int], None]] = None,
) -> None:
    entry_end = entry.offset + entry.original_length
    exp = sparse_expanded_size(img_fp, entry)
    os.lseek(dst_fd, dst_offset, os.SEEK_SET)

    if exp is None:
        img_fp.seek(entry.offset, os.SEEK_SET)
        rem = entry.original_length
        while rem > 0:
            buf = img_fp.read(min(rem, CHUNK_SIZE))
            if not buf:
                raise RuntimeError(f"Truncated raw entry '{entry.filename}'")
            write_view(dst_fd, buf, progress_cb)
            rem -= len(buf)
        return

    img_fp.seek(entry.offset, os.SEEK_SET)
    fhdr = img_fp.read(28)
    if len(fhdr) < 28:
        raise RuntimeError(f"Truncated sparse header in '{entry.filename}'")
    _, _, _, f_hdr_sz, c_hdr_sz, blk_sz, _total_blks, total_chunks, _ = struct.unpack(
        "<IHHHHIIII", fhdr
    )
    if f_hdr_sz > 28:
        target = img_fp.tell() + (f_hdr_sz - 28)
        if target > entry_end:
            raise RuntimeError(f"Sparse file header extends past entry '{entry.filename}'")
        img_fp.seek(target, os.SEEK_SET)

    zero_buf = memoryview(b"\x00" * CHUNK_SIZE)
    for chunk_idx in range(total_chunks):
        if img_fp.tell() + c_hdr_sz > entry_end:
            raise RuntimeError(
                f"Truncated sparse chunk header {chunk_idx} in '{entry.filename}'"
            )
        chdr = img_fp.read(12)
        if len(chdr) < 12:
            raise RuntimeError(
                f"Truncated sparse chunk header {chunk_idx} in '{entry.filename}'"
            )
        ctype, _, csz, tsz = struct.unpack("<HHII", chdr)
        if tsz < c_hdr_sz:
            raise RuntimeError(
                f"Invalid sparse chunk size {tsz} < {c_hdr_sz} in '{entry.filename}'"
            )
        if c_hdr_sz > 12:
            img_fp.seek(c_hdr_sz - 12, os.SEEK_CUR)

        payload_len = tsz - c_hdr_sz
        payload_end = img_fp.tell() + payload_len
        if payload_end > entry_end:
            raise RuntimeError(
                f"Truncated sparse chunk payload {chunk_idx} in '{entry.filename}'"
            )

        out_bytes = csz * blk_sz
        if ctype == 0xCAC1:  # RAW
            if payload_len != out_bytes:
                raise RuntimeError(
                    f"Sparse RAW chunk length mismatch in '{entry.filename}': "
                    f"payload={payload_len}, expected={out_bytes}"
                )
            rem = payload_len
            while rem > 0:
                buf = img_fp.read(min(rem, CHUNK_SIZE))
                if not buf:
                    raise RuntimeError(f"Truncated sparse RAW chunk in '{entry.filename}'")
                write_view(dst_fd, buf, progress_cb)
                rem -= len(buf)
        elif ctype == 0xCAC2:  # FILL
            if payload_len < 4:
                raise RuntimeError(f"Truncated sparse FILL chunk in '{entry.filename}'")
            pat = img_fp.read(4)
            if payload_len > 4:
                img_fp.seek(payload_len - 4, os.SEEK_CUR)
            fill_block = memoryview(pat * (CHUNK_SIZE // 4))
            rem = out_bytes
            while rem > 0:
                w = min(rem, len(fill_block))
                write_view(dst_fd, fill_block[:w], progress_cb)
                rem -= w
        elif ctype == 0xCAC3:  # DONT_CARE
            if payload_len > 0:
                img_fp.seek(payload_len, os.SEEK_CUR)
            rem = out_bytes
            while rem > 0:
                w = min(rem, len(zero_buf))
                write_view(dst_fd, zero_buf[:w], progress_cb)
                rem -= w
        elif ctype == 0xCAC4:  # CRC32
            if payload_len > 0:
                img_fp.seek(payload_len, os.SEEK_CUR)
        else:
            raise RuntimeError(
                f"Unsupported sparse chunk type 0x{ctype:04x} in '{entry.filename}'"
            )


def flash_plan_to_fd(img_fp, dst_fd: int, plan: dict, show_progress: bool = True) -> None:
    total_bytes = plan["total_bytes"]
    written = 0
    start_t = time.monotonic()
    last_draw = 0.0
    bar_width = 30

    def render(done: int, final: bool = False) -> None:
        nonlocal last_draw
        if not show_progress:
            return
        now = time.monotonic()
        if not final and (now - last_draw) < 0.1:
            return
        last_draw = now
        elapsed = max(now - start_t, 1e-6)
        pct = min(done * 100.0 / total_bytes, 100.0) if total_bytes > 0 else 100.0
        filled = int(bar_width * done // total_bytes) if total_bytes > 0 else bar_width
        bar = "#" * filled + "-" * (bar_width - filled)
        speed = (done / 1048576.0) / elapsed
        done_mib = done / 1048576.0
        total_mib = total_bytes / 1048576.0
        if done >= total_bytes:
            eta_str = "0s"
        elif speed > 0:
            eta = int((total_bytes - done) / (done / elapsed))
            eta_str = f"{eta // 60}m{eta % 60:02d}s" if eta >= 60 else f"{eta}s"
        else:
            eta_str = "--s"
        end = "\n" if final else "\r"
        sys.stdout.write(
            f"\r[{bar}] {pct:5.1f}%  {done_mib:7.1f}/{total_mib:.1f} MiB  "
            f"{speed:5.1f} MiB/s  ETA {eta_str:>6}{end}"
        )
        sys.stdout.flush()

    def advance(n: int) -> None:
        nonlocal written
        written += n
        render(written, final=False)

    write_all(dst_fd, 0, plan["phys_primary"], advance)

    write_all(dst_fd, plan["boot0_start"] * SECTOR, plan["boot0_data"], advance)
    write_all(dst_fd, 256 * SECTOR, plan["boot0_data"], advance)

    write_all(dst_fd, 24576 * SECTOR, plan["bootpkg_data"], advance)
    write_all(dst_fd, plan["bootpkg_start"] * SECTOR, plan["bootpkg_data"], advance)

    write_all(dst_fd, plan["logic_offset"] * SECTOR, plan["log_primary"], advance)

    for _, phys_sec, entry, _, _ in plan["write_jobs"]:
        stream_entry_to_dev(img_fp, dst_fd, phys_sec * SECTOR, entry, advance)

    write_all(dst_fd, plan["phys_bak_ent_lba"] * SECTOR, plan["phys_backup"], advance)

    os.fsync(dst_fd)
    render(total_bytes, final=True)


def _unescape_mountinfo(path: str) -> str:
    return (
        path.replace("\\040", " ")
        .replace("\\011", "\t")
        .replace("\\012", "\n")
        .replace("\\134", "\\")
    )


def _read_uevent(sys_blk: str) -> Dict[str, str]:
    info: Dict[str, str] = {}
    uevent_path = os.path.join(sys_blk, "uevent")
    try:
        with open(uevent_path, "r", encoding="utf-8", errors="replace") as fp:
            for line in fp:
                line = line.strip()
                if "=" in line:
                    k, v = line.split("=", 1)
                    info[k] = v
    except OSError:
        pass
    return info


def _parse_dev_file(sys_blk: str) -> Optional[Tuple[int, int]]:
    dev_file = os.path.join(sys_blk, "dev")
    try:
        with open(dev_file, "r", encoding="utf-8") as fp:
            raw = fp.read().strip()
        maj_s, min_s = raw.split(":", 1)
        return int(maj_s), int(min_s)
    except (OSError, ValueError):
        return None


def _resolve_parent_disks(dev_num: Tuple[int, int], seen: Optional[Set[Tuple[int, int]]] = None) -> Set[Tuple[int, int]]:
    if seen is None:
        seen = set()
    if dev_num in seen:
        return set()
    seen.add(dev_num)

    maj, min_ = dev_num
    sys_link = f"/sys/dev/block/{maj}:{min_}"
    if not os.path.exists(sys_link):
        return {dev_num}
    sys_blk = os.path.realpath(sys_link)

    # If this is a partition, climb to parent block device directory.
    if os.path.exists(os.path.join(sys_blk, "partition")):
        parent_dir = os.path.dirname(sys_blk)
        parent_dev = _parse_dev_file(parent_dir)
        if parent_dev is not None:
            return _resolve_parent_disks(parent_dev, seen)

    # If this is a stacked device (LVM, dm-crypt, MD RAID), walk its slaves.
    slaves_dir = os.path.join(sys_blk, "slaves")
    if os.path.isdir(slaves_dir):
        parents: Set[Tuple[int, int]] = set()
        try:
            entries = os.listdir(slaves_dir)
        except OSError:
            entries = []
        for name in entries:
            slave_dev = _parse_dev_file(os.path.join(slaves_dir, name))
            if slave_dev is not None:
                parents.update(_resolve_parent_disks(slave_dev, seen))
        if parents:
            parents.add(dev_num)
            return parents

    return {dev_num}


def _parse_mountinfo() -> List[Tuple[Optional[Tuple[int, int]], str, str]]:
    """Return list of (dev_maj_min, mountpoint, source)."""
    results: List[Tuple[Optional[Tuple[int, int]], str, str]] = []
    try:
        with open("/proc/self/mountinfo", "r", encoding="utf-8", errors="replace") as fp:
            for line in fp:
                parts = line.split()
                if len(parts) < 10:
                    continue
                try:
                    sep = parts.index("-")
                except ValueError:
                    continue
                if sep + 2 >= len(parts):
                    continue
                maj_min: Optional[Tuple[int, int]] = None
                if ":" in parts[2]:
                    try:
                        maj_s, min_s = parts[2].split(":", 1)
                        maj_min = (int(maj_s), int(min_s))
                    except ValueError:
                        pass
                mountpoint = _unescape_mountinfo(parts[4])
                source = _unescape_mountinfo(parts[sep + 2])
                results.append((maj_min, mountpoint, source))
    except OSError:
        pass
    return results


def get_root_disk_devnums() -> Tuple[Set[Tuple[int, int]], Set[str]]:
    devnums: Set[Tuple[int, int]] = set()
    paths: Set[str] = set()

    for maj_min, mp, src in _parse_mountinfo():
        if mp != "/":
            continue
        if maj_min is not None:
            devnums.update(_resolve_parent_disks(maj_min))
        if src.startswith("/"):
            real_src = os.path.realpath(src)
            try:
                st = os.stat(real_src)
                if stat.S_ISBLK(st.st_mode):
                    devnums.update(_resolve_parent_disks((os.major(st.st_rdev), os.minor(st.st_rdev))))
            except OSError:
                pass
            paths.add(real_src)

    # Cross-check with findmnt + lsblk when available.
    if shutil.which("findmnt") and shutil.which("lsblk"):
        try:
            res = subprocess.run(
                ["findmnt", "-no", "SOURCE", "/"],
                capture_output=True,
                text=True,
                check=False,
            )
            root_src = res.stdout.strip()
            if root_src:
                root_real = os.path.realpath(root_src)
                pk = subprocess.run(
                    ["lsblk", "-ndo", "PKNAME", root_real],
                    capture_output=True,
                    text=True,
                    check=False,
                ).stdout.strip()
                root_disk = f"/dev/{pk}" if pk else root_real
                root_disk_real = os.path.realpath(root_disk)
                paths.add(root_disk_real)
                try:
                    st = os.stat(root_disk_real)
                    if stat.S_ISBLK(st.st_mode):
                        devnums.update(
                            _resolve_parent_disks((os.major(st.st_rdev), os.minor(st.st_rdev)))
                        )
                except OSError:
                    pass
        except OSError:
            pass

    return devnums, paths


def validate_block_device(raw_dev: str) -> Tuple[str, int, Tuple[int, int]]:
    dev = os.path.realpath(raw_dev)
    try:
        st = os.stat(dev)
    except OSError as exc:
        raise RuntimeError(f"Target is not accessible: {raw_dev} ({exc})") from exc

    if not stat.S_ISBLK(st.st_mode):
        raise RuntimeError(f"Target is not a block device: {raw_dev} ({dev})")

    dev_num = (os.major(st.st_rdev), os.minor(st.st_rdev))
    maj, min_ = dev_num
    sys_blk = os.path.realpath(f"/sys/dev/block/{maj}:{min_}")

    if os.path.exists(os.path.join(sys_blk, "partition")):
        raise RuntimeError(f"Target must be a whole disk (not a partition): {dev} (type: part)")

    if shutil.which("lsblk"):
        res = subprocess.run(
            ["lsblk", "-ndo", "TYPE", dev],
            capture_output=True,
            text=True,
            check=False,
        )
        dev_type = res.stdout.strip()
        if dev_type != "disk":
            raise RuntimeError(
                f"Target must be a whole disk (not a partition): {dev} (type: {dev_type or 'unknown'})"
            )
    else:
        uevent = _read_uevent(sys_blk)
        dev_type = uevent.get("DEVTYPE", "")
        dev_name = uevent.get("DEVNAME", os.path.basename(dev))
        if dev_type != "disk" or dev_name.startswith(VIRTUAL_DISK_PREFIXES):
            raise RuntimeError(
                f"Target must be a whole disk (not a partition): {dev} (type: {dev_type or 'unknown'})"
            )

    dev_bytes: Optional[int] = None
    size_path = os.path.join(sys_blk, "size")
    try:
        with open(size_path, "r", encoding="utf-8") as fp:
            dev_bytes = int(fp.read().strip()) * SECTOR
    except (OSError, ValueError):
        pass

    if dev_bytes is None and shutil.which("lsblk"):
        res = subprocess.run(
            ["lsblk", "-bndo", "SIZE", dev],
            capture_output=True,
            text=True,
            check=False,
        )
        raw_size = res.stdout.strip()
        if raw_size.isdigit():
            dev_bytes = int(raw_size)

    if dev_bytes is None:
        raise RuntimeError(f"Failed to determine size of block device: {dev}")

    if dev_bytes <= MIN_DEV_BYTES or dev_bytes >= MAX_DEV_BYTES:
        dev_gib = dev_bytes / 1073741824.0
        raise RuntimeError(
            f"Target device size must be > 2 GiB and < 34 GiB: "
            f"{dev} is {dev_gib:.2f} GiB ({dev_bytes} bytes)"
        )

    root_devnums, root_paths = get_root_disk_devnums()
    if dev_num in root_devnums or dev in root_paths:
        raise RuntimeError(f"Refusing to overwrite the OS root disk: {dev}")

    return dev, dev_bytes, dev_num


def get_mounted_partitions(dev_maj_min: Tuple[int, int]) -> List[Tuple[str, str]]:
    mounted: List[Tuple[str, str]] = []
    seen_mps: Set[str] = set()

    for maj_min, mp, src in _parse_mountinfo():
        if mp in seen_mps:
            continue
        candidate: Optional[Tuple[int, int]] = None
        if maj_min is not None and os.path.exists(f"/sys/dev/block/{maj_min[0]}:{maj_min[1]}"):
            candidate = maj_min
        elif src.startswith("/"):
            try:
                st = os.stat(os.path.realpath(src))
                if stat.S_ISBLK(st.st_mode):
                    candidate = (os.major(st.st_rdev), os.minor(st.st_rdev))
            except OSError:
                continue

        if candidate is None:
            continue
        if dev_maj_min in _resolve_parent_disks(candidate):
            mounted.append((src, mp))
            seen_mps.add(mp)

    # Unmount nested mountpoints before their parents.
    mounted.sort(key=lambda item: len(item[1]), reverse=True)
    return mounted


def unmount_partitions(dev_maj_min: Tuple[int, int]) -> None:
    mounted = get_mounted_partitions(dev_maj_min)
    for part, mp in mounted:
        print(f"  Unmounting {part} ({mp})")
        subprocess.run(["umount", mp], check=True)


def reread_partition_table(dev: str) -> None:
    if shutil.which("partprobe"):
        res = subprocess.run(["partprobe", dev], stderr=subprocess.DEVNULL, check=False)
        if res.returncode == 0:
            return
    if shutil.which("blockdev"):
        subprocess.run(["blockdev", "--rereadpt", dev], stderr=subprocess.DEVNULL, check=False)


def print_block_summary(dev: str, fstab_label: str = "SIZE,MODEL,TRAN,MOUNTPOINTS") -> None:
    if shutil.which("lsblk"):
        subprocess.run(["lsblk", "-o", f"NAME,{fstab_label}", dev], check=False)


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog=os.path.basename(sys.argv[0]),
        description=(
            "Parse an Allwinner IMAGEWTY firmware (.img) in pure Python and stream an "
            "SD Startup Card (Boot Card) layout directly to the target block device. "
            "Requires no openixcli binary and no temporary unpack directory. "
            "Target device must be a whole disk with capacity > 2 GiB and < 34 GiB."
        ),
        epilog=f"Example:\n  {os.path.basename(sys.argv[0])} tina.img /dev/sdb",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-y", "--yes", action="store_true", help="Skip interactive confirmation prompt"
    )
    parser.add_argument("--_elevated", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("firmware", metavar="firmware.img", help="Path to IMAGEWTY firmware image")
    parser.add_argument("block_device", metavar="block_device", help="Target whole-disk block device")
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)

    img_path = args.firmware
    if not os.path.isfile(img_path) or not os.access(img_path, os.R_OK):
        print(f"Error: Firmware file not found or not readable: {img_path}", file=sys.stderr)
        return 1

    try:
        dev, dev_bytes, dev_num = validate_block_device(args.block_device)
        image = ImageWty.open(img_path)
        with open(img_path, "rb") as img_fp:
            plan = prepare_flash_plan(image, img_fp, dev_bytes)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if not args._elevated:
        print(f"Firmware : {img_path} (IMAGEWTY v0x{image.header_version:04x}, {len(image.entries)} files)")
        print(f"Target   : {dev} ({dev_bytes // 1048576} MiB)")
        print("")
        print_block_summary(dev, "SIZE,MODEL,TRAN,MOUNTPOINTS")
        print("")

        if not args.yes:
            try:
                confirm = input(
                    f"WARNING: All data on {dev} will be destroyed. Type 'yes' to continue: "
                )
            except EOFError:
                print("\nAborted.")
                return 1
            if confirm != "yes":
                print("Aborted.")
                return 1

    if os.geteuid() != 0:
        if not shutil.which("sudo"):
            print("Error: Root privileges are required and 'sudo' is not available.", file=sys.stderr)
            return 1
        os.execvp(
            "sudo",
            [
                "sudo",
                "--",
                sys.executable,
                os.path.abspath(__file__),
                "--_elevated",
                "--",
                os.path.abspath(img_path),
                dev,
            ],
        )

    try:
        print(f"[1/2] Unmounting any mounted partitions on {dev}...")
        unmount_partitions(dev_num)

        print(f"[2/2] Writing SD Startup Card layout to {dev}...")
        print(
            f"  Layout: boot0@{plan['boot0_start']}/256, "
            f"bootpkg@24576/{plan['bootpkg_start']}, logic_offset={plan['logic_offset']}"
        )
        for name, phys_sec, _entry, psize, is_sparse in plan["write_jobs"]:
            kind = "sparse" if is_sparse else "raw"
            print(f"  Part  : {name:<14s} -> sector {phys_sec:<8d} ({psize / 1048576:.2f} MiB, {kind})")

        with open(img_path, "rb") as img_fp:
            dst_fd = os.open(dev, os.O_WRONLY | os.O_DSYNC)
            try:
                flash_plan_to_fd(img_fp, dst_fd, plan, show_progress=True)
                try:
                    fcntl.ioctl(dst_fd, BLKRRPART)
                except OSError:
                    pass
            finally:
                os.close(dst_fd)

        os.sync()
        reread_partition_table(dev)
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print("")
    print_block_summary(dev, "SIZE,FSTYPE,PARTLABEL")
    print(f"Done! {dev} is ready.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


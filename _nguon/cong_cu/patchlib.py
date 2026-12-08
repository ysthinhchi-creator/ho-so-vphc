# -*- coding: utf-8 -*-
"""Áp dụng nghị định sửa đổi, bổ sung vào văn bản gốc (theo dòng) trước khi tách hành vi, để thư viện luôn là văn bản đang hiện hành.

Doc(text).replace_khoan / remove_khoan / add_khoan / replace_diem / add_diem / remove_diem  →  doc.text()
Các điểm/khoản bị sửa được ghi vào doc.touched để gắn chú thích "được sửa đổi, bổ sung bởi …" vào căn cứ pháp lý của hành vi.
"""
import re


class Doc:
    def __init__(self, text):
        self.L = [l.strip() for l in text.split("\n") if l.strip()]
        self.touched = {}          # (dieu, khoan, diem|None) -> câu trích văn bản sửa đổi

    # ---- định vị -------------------------------------------------------
    def _art(self, n):
        s = next((i for i, l in enumerate(self.L) if re.match(r"^Điều\s+%d\.\s" % n, l)), None)
        if s is None:
            raise KeyError(f"Không thấy Điều {n}")
        e = next((i for i in range(s + 1, len(self.L)) if re.match(r"^Điều\s+\d+\.\s", self.L[i])), len(self.L))
        return s, e

    def _khoan(self, n, k):
        s, e = self._art(n)
        ks = next((i for i in range(s + 1, e) if re.match(r"^%s\.\s" % re.escape(str(k)), self.L[i])), None)
        if ks is None:
            raise KeyError(f"Không thấy khoản {k} Điều {n}")
        ke = next((i for i in range(ks + 1, e) if re.match(r"^\d+[a-z]?\.\s", self.L[i])), e)
        return ks, ke

    def _diem(self, n, k, d):
        ks, ke = self._khoan(n, k)
        ds = next((i for i in range(ks + 1, ke) if re.match(r"^%s\)\s" % re.escape(d), self.L[i])), None)
        if ds is None:
            raise KeyError(f"Không thấy điểm {d} khoản {k} Điều {n}")
        de = next((i for i in range(ds + 1, ke) if re.match(r"^[a-zđ]\)\s", self.L[i])), ke)
        return ds, de, ks, ke

    def _mark(self, n, k, d, cite):
        if cite:
            self.touched[(n, str(k), d)] = cite

    # ---- thao tác ------------------------------------------------------
    def replace_khoan(self, n, k, lines, cite=None):
        ks, ke = self._khoan(n, k)
        self.L[ks:ke] = [l.strip() for l in lines if l.strip()]
        self._mark(n, k, None, cite)

    def remove_khoan(self, n, k):
        ks, ke = self._khoan(n, k)
        del self.L[ks:ke]

    def add_khoan(self, n, k, lines, after, cite=None):
        _, ke = self._khoan(n, after)
        self.L[ke:ke] = [l.strip() for l in lines if l.strip()]
        self._mark(n, k, None, cite)

    def replace_diem(self, n, k, d, text, cite=None):
        ds, de, _, _ = self._diem(n, k, d)
        self.L[ds:de] = [f"{d}) {text.strip()}"]
        self._mark(n, k, d, cite)

    def add_diem(self, n, k, d, text, after=None, cite=None):
        if after:
            _, at, _, _ = self._diem(n, k, after)
        else:
            ks, ke = self._khoan(n, k)
            at = ke
        self.L[at:at] = [f"{d}) {text.strip()}"]
        self._mark(n, k, d, cite)

    def remove_diem(self, n, k, d):
        ds, de, _, _ = self._diem(n, k, d)
        del self.L[ds:de]

    def replace_phrase(self, n, old, new, k=None):
        """Thay cụm từ trong Điều (hoặc khoản k)."""
        s, e = self._khoan(n, k) if k else self._art(n)
        hit = 0
        for i in range(s, e):
            if old in self.L[i]:
                self.L[i] = self.L[i].replace(old, new)
                hit += 1
        if not hit:
            raise KeyError(f"Không thấy cụm '{old}' ở Điều {n}")

    def text(self):
        return "\n".join(self.L)

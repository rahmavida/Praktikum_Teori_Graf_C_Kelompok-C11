"""
Largest Monotonically Increasing Subsequence (LIS) dengan pendekatan TREE
(Tugas Praktikum 1 - Teori Graph: Tree)

Ide :
  * Root kosong. Anak root = SEMUA angka pada urutan (tiap angka bisa jadi awal)
  * Anak dari sebuah node (angka di indeks i) = angka di indeks j > i yang nilainya lebih besar dari node tersebut
  * Jalur root -> leaf terpanjang = Largest Monotonically Increasing Subsequence

Cara pakai:
  python lis_tree.py                      -> GUI (Tkinter)
  python lis_tree.py --cli                -> mode terminal, input diketik manual
  python lis_tree.py --input "4 1 13 7"   -> mode terminal, input dari argumen
  python lis_tree.py --file angka.txt     -> mode terminal, input dari file
  tambahan: --out tree.svg (simpan gambar), --non-strict (nilai sama boleh)

"""

import argparse
import re
import sys

MAX_NODES = 200_000   # batas aman: tree bisa membesar eksponensial
DRAW_LIMIT = 1500     # batas jumlah node yang masih digambar agar terbaca
DEFAULT_SEQ = "4, 1, 13, 7, 0, 2, 8, 11, 3"


# ----------------------------------------------------------------------
# 1. ALGORITMA 
# ----------------------------------------------------------------------
class TreeTooLarge(Exception):
    pass


class Node:
    __slots__ = ("value", "index", "children", "height")

    def __init__(self, value, index):
        self.value = value        # None untuk root
        self.index = index        # posisi pada urutan asli (-1 untuk root)
        self.children = []
        self.height = 1           # banyak node pada jalur terpanjang ke bawah (termasuk dirinya)


def build_tree(seq, strict=True):
    """Bangun tree. strict=True -> hanya nilai yang LEBIH BESAR jadi anak;
    strict=False -> nilai yang sama juga boleh (non-decreasing)."""
    count = [0]

    def ok(child_val, parent_val):
        if parent_val is None:          # root menerima semua angka
            return True
        return child_val > parent_val if strict else child_val >= parent_val

    def build(value, index):
        count[0] += 1
        if count[0] > MAX_NODES:
            raise TreeTooLarge(
                f"Tree melebihi {MAX_NODES:,} node. Perkecil jumlah angka "
                "(tree bisa tumbuh eksponensial untuk urutan yang hampir naik semua).")
        node = Node(value, index)
        for j in range(index + 1, len(seq)):
            if ok(seq[j], value):
                node.children.append(build(seq[j], j))
        if node.children:
            node.height = 1 + max(c.height for c in node.children)
        return node

    root = build(None, -1)
    return root, count[0]


def longest_paths(root):
    """Kembalikan (semua LIS, himpunan id node & edge yang berada di LIS)."""
    results, on_nodes, on_edges = [], set(), set()

    def dfs(node, path):
        on_nodes.add(id(node))
        if not node.children:
            results.append(path[:])
            return
        for c in node.children:
            if c.height == node.height - 1:      # hanya ikuti cabang terpanjang
                on_edges.add((id(node), id(c)))
                path.append(c.value)
                dfs(c, path)
                path.pop()

    dfs(root, [])
    return results, on_nodes, on_edges


# ----------------------------------------------------------------------
# 2. INPUT
# ----------------------------------------------------------------------
def parse_numbers(text):
    tokens = [t for t in re.split(r"[,\s;]+", text.strip()) if t]
    if not tokens:
        raise ValueError("Input kosong. Masukkan minimal satu angka.")
    nums = []
    for t in tokens:
        try:
            x = float(t)
        except ValueError:
            raise ValueError(f"'{t}' bukan angka yang valid.")
        nums.append(int(x) if x.is_integer() else x)
    return nums


def read_file(path):
    with open(path, encoding="utf-8") as f:
        return parse_numbers(f.read())


# ----------------------------------------------------------------------
# 3. VISUALISASI 
# ----------------------------------------------------------------------
PAD, CELL_Y = 30, 72
RED, RED_FILL, GREY = "#d62728", "#ffd9d9", "#b0b0b0"


def _iter(node):
    yield node
    for c in node.children:
        yield from _iter(c)


def _layout(root):
    """Posisi (kolom, kedalaman): leaf berurutan, induk di tengah anak-anaknya."""
    pos, next_x = {}, [0]

    def place(node, depth):
        if not node.children:
            x = next_x[0]
            next_x[0] += 1
        else:
            xs = [place(c, depth + 1) for c in node.children]
            x = sum(xs) / len(xs)
        pos[id(node)] = (x, depth)
        return x

    place(root, 0)
    return pos, next_x[0]


def build_scene(root, on_nodes, on_edges):
    """Ubah tree jadi daftar garis & lingkaran berkoordinat piksel
    (dipakai bersama oleh Canvas dan penyimpan SVG)."""
    pos, n_leaf = _layout(root)
    depth = max(d for _, d in pos.values())
    labels = {id(n): ("root" if n.value is None else str(n.value)) for n in _iter(root)}
    radius = {k: max(16, 5 + 4.5 * len(v)) for k, v in labels.items()}
    cell_x = max(42, 2 * max(radius.values()) + 8)
    margin = PAD + max(radius.values())

    def px(node):
        x, d = pos[id(node)]
        return margin + x * cell_x, margin + d * CELL_Y

    lines, nodes = [], []
    for node in _iter(root):
        x, y = px(node)
        nodes.append((x, y, labels[id(node)], id(node) in on_nodes, radius[id(node)]))
        for c in node.children:
            x1, y1 = px(c)
            lines.append((x, y, x1, y1, (id(node), id(c)) in on_edges))
    lines.sort(key=lambda l: l[4])          # garis merah digambar terakhir (di atas)
    return {"w": int((max(n_leaf, 1) - 1) * cell_x + 2 * margin),
            "h": int(depth * CELL_Y + 2 * margin), "lines": lines, "nodes": nodes}


def draw_on_canvas(canvas, sc):
    canvas.delete("all")
    for x0, y0, x1, y1, hit in sc["lines"]:
        canvas.create_line(x0, y0, x1, y1, fill=RED if hit else GREY, width=3 if hit else 1)
    for x, y, label, hit, r in sc["nodes"]:
        canvas.create_oval(x - r, y - r, x + r, y + r, fill=RED_FILL if hit else "white",
                           outline=RED if hit else "#707070", width=2 if hit else 1)
        canvas.create_text(x, y, text=label, font=("Segoe UI", 9))
    canvas.config(scrollregion=(0, 0, sc["w"], sc["h"]))


def scene_to_svg(sc):
    from html import escape
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{sc["w"]}" height="{sc["h"]}" '
         f'viewBox="0 0 {sc["w"]} {sc["h"]}">',
         '<rect width="100%" height="100%" fill="white"/>']
    for x0, y0, x1, y1, hit in sc["lines"]:
        p.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
                 f'stroke="{RED if hit else GREY}" stroke-width="{3 if hit else 1}"/>')
    for x, y, label, hit, r in sc["nodes"]:
        p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{RED_FILL if hit else "white"}" '
                 f'stroke="{RED if hit else "#707070"}" stroke-width="{2 if hit else 1}"/>')
        p.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" dominant-baseline="central" '
                 f'font-family="Arial, sans-serif" font-size="12">{escape(label)}</text>')
    p.append("</svg>")
    return "\n".join(p)


# ----------------------------------------------------------------------
# 4. PEMROSESAN GABUNGAN (dipakai CLI & GUI)
# ----------------------------------------------------------------------
def solve(seq, strict=True):
    root, n_nodes = build_tree(seq, strict)
    paths, on_nodes, on_edges = longest_paths(root)
    return {"root": root, "n_nodes": n_nodes, "paths": paths,
            "length": root.height - 1, "on_nodes": on_nodes, "on_edges": on_edges}


def tree_to_text(root, on_nodes, max_lines=3000):
    """Tree versi teks. Tanda * = node yang berada di jalur LIS."""
    lines = ["root"]

    def walk(node, prefix):
        for i, c in enumerate(node.children):
            if len(lines) > max_lines:
                return
            last = i == len(node.children) - 1
            mark = " *" if id(c) in on_nodes else ""
            lines.append(f"{prefix}{'`-- ' if last else '|-- '}{c.value}{mark}")
            walk(c, prefix + ("    " if last else "|   "))

    walk(root, "")
    if len(lines) > max_lines:
        lines = lines[:max_lines] + ["... (tree terlalu panjang, sisanya tidak ditampilkan)"]
    return "\n".join(lines)


def result_sections(seq, res, strict=True):
    """Daftar (judul, isi) untuk output; dipakai CLI dan GUI."""
    paths = "\n".join(f" {i}. [{', '.join(map(str, p))}]"
                      for i, p in enumerate(res["paths"], 1))
    return [
        (f"Deret input (n: {len(seq)}):", f"[{', '.join(map(str, seq))}]"),
        ("Aturan:", "naik tegas (<)" if strict else "naik tidak turun (<=)"),
        ("Panjang LIS:", str(res["length"])),
        (f"Semua LIS yang ditemukan ({len(res['paths'])}):", paths),
        ("Struktur Tree (* = node di jalur LIS):", tree_to_text(res["root"], res["on_nodes"])),
    ]


def format_result(seq, res, strict=True):
    out = []
    for head, body in result_sections(seq, res, strict):
        out.append(f"{head}\n{body}" if "\n" in body else f"{head} {body}")
    return "\n\n".join(out)


def make_scene(res):
    if res["n_nodes"] > DRAW_LIMIT:
        return None
    return build_scene(res["root"], res["on_nodes"], res["on_edges"])


# ----------------------------------------------------------------------
# 5. MODE TERMINAL
# ----------------------------------------------------------------------
def run_cli(args):
    if args.file:
        seq = read_file(args.file)
    elif args.input:
        seq = parse_numbers(args.input)
    else:
        seq = parse_numbers(input(f"Masukkan urutan angka (contoh: {DEFAULT_SEQ}): "))
    strict = not args.non_strict
    res = solve(seq, strict)
    print(format_result(seq, res, strict))
    if args.out:
        sc = make_scene(res)
        if sc is None:
            print(f"\nTree terlalu besar untuk digambar (>{DRAW_LIMIT} node).")
        else:
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(scene_to_svg(sc))
            print(f"\nGambar tree disimpan ke {args.out}")


# ----------------------------------------------------------------------
# 6. MODE GUI (Tkinter) -  kotak INPUT di atas, kotak OUTPUT di bawah
# ----------------------------------------------------------------------
def run_gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox

    BG_IN, BG_OUT = "#e8f1fb", "#eaf5e4"
    F_MONO, F_UI, F_BOLD = ("Consolas", 11), ("Segoe UI", 10), ("Segoe UI", 10, "bold")

    win = tk.Tk()
    win.title("LIS dengan Tree")
    win.geometry("780x700")
    win.configure(bg="#f2f2f2")
    state = {"res": None}

    # ---------------- INPUT ----------------
    f_in = tk.LabelFrame(win, text="  INPUT  ", font=("Segoe UI", 11, "bold"),
                         fg="#0b5394", bg=BG_IN, padx=12, pady=8)
    f_in.pack(fill="x", padx=12, pady=(12, 6))
    tk.Label(f_in, text="Masukkan deret angka (pisahkan dengan spasi):",
             font=F_UI, bg=BG_IN).pack(anchor="w")
    entry = tk.Entry(f_in, font=F_MONO)
    entry.insert(0, "4 1 13 7 0 2 8 11 3")
    entry.pack(fill="x", pady=6)

    row = tk.Frame(f_in, bg=BG_IN)
    row.pack(fill="x")
    strict_var = tk.BooleanVar(value=True)
    tk.Checkbutton(row, text="Naik tegas (nilai sama tidak boleh)", variable=strict_var,
                   font=F_UI, bg=BG_IN, activebackground=BG_IN).pack(side="left")

    # ---------------- OUTPUT ----------------
    f_out = tk.LabelFrame(win, text="  OUTPUT  ", font=("Segoe UI", 11, "bold"),
                          fg="#274e13", bg=BG_OUT, padx=12, pady=8)
    f_out.pack(fill="both", expand=True, padx=12, pady=(6, 12))

    box_wrap = tk.Frame(f_out)
    box_wrap.pack(fill="both", expand=True)
    sb = tk.Scrollbar(box_wrap)
    sb.pack(side="right", fill="y")
    sbx = tk.Scrollbar(box_wrap, orient="horizontal")
    sbx.pack(side="bottom", fill="x")
    out = tk.Text(box_wrap, font=F_MONO, bg="white", yscrollcommand=sb.set,
                  xscrollcommand=sbx.set, state="disabled", wrap="none", padx=8, pady=6)
    out.pack(side="left", fill="both", expand=True)
    sb.config(command=out.yview)
    sbx.config(command=out.xview)
    out.tag_configure("h", font=("Consolas", 11, "bold"), foreground="#274e13")

    def write(sections):
        out.config(state="normal")
        out.delete("1.0", "end")
        for head, body in sections:
            out.insert("end", head, "h")
            out.insert("end", ("\n" if "\n" in body else " ") + body + "\n\n")
        out.config(state="disabled")

    # ---------------- aksi ----------------
    def process(_e=None):
        try:
            seq = parse_numbers(entry.get())
            res = solve(seq, strict_var.get())
        except (ValueError, TreeTooLarge) as e:
            messagebox.showerror("Input tidak valid", str(e))
            return
        state["res"] = res
        write(result_sections(seq, res, strict_var.get()))

    def load_file():
        path = filedialog.askopenfilename(filetypes=[("Teks", "*.txt"), ("Semua", "*.*")])
        if not path:
            return
        try:
            seq = read_file(path)
        except (OSError, ValueError) as e:
            messagebox.showerror("Gagal membaca file", str(e))
            return
        entry.delete(0, "end")
        entry.insert(0, " ".join(map(str, seq)))
        process()

    def clear():
        entry.delete(0, "end")
        state["res"] = None
        write([])
        entry.focus()

    def show_image():
        res = state["res"]
        if res is None:
            messagebox.showinfo("Info", "Klik Proses dulu.")
            return
        sc = make_scene(res)
        if sc is None:
            messagebox.showinfo("Info", f"Tree terlalu besar untuk digambar (> {DRAW_LIMIT} node).")
            return
        top = tk.Toplevel(win)
        top.title("Gambar Tree  (garis merah = jalur LIS)")
        top.geometry(f"{min(sc['w'] + 30, 1200)}x{min(sc['h'] + 30, 700)}")
        sy = tk.Scrollbar(top)
        sy.pack(side="right", fill="y")
        sx = tk.Scrollbar(top, orient="horizontal")
        sx.pack(side="bottom", fill="x")
        cv = tk.Canvas(top, bg="white", yscrollcommand=sy.set, xscrollcommand=sx.set)
        cv.pack(fill="both", expand=True)
        sy.config(command=cv.yview)
        sx.config(command=cv.xview)
        draw_on_canvas(cv, sc)

    def save_image():
        res = state["res"]
        sc = make_scene(res) if res else None
        if sc is None:
            messagebox.showinfo("Info", "Belum ada gambar yang bisa disimpan.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".svg",
                                            filetypes=[("SVG (buka di browser)", "*.svg")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(scene_to_svg(sc))

    def btn(parent, text, cmd, bold=False, **kw):
        return tk.Button(parent, text=text, command=cmd, font=F_BOLD if bold else F_UI,
                         padx=10, pady=3, **kw)

    btn(row, "Hapus", clear).pack(side="right", padx=(4, 0))
    btn(row, "Muat dari file", load_file).pack(side="right", padx=4)
    btn(row, "Proses", process, bold=True, bg="#0b5394", fg="white").pack(side="right", padx=4)

    bar = tk.Frame(f_out, bg=BG_OUT)
    bar.pack(fill="x", pady=(8, 0))
    btn(bar, "Tampilkan gambar tree", show_image).pack(side="left")
    btn(bar, "Simpan gambar", save_image).pack(side="left", padx=6)

    entry.bind("<Return>", process)
    entry.focus()
    process()
    win.mainloop()


# ----------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="LIS dengan pendekatan tree")
    ap.add_argument("--cli", action="store_true", help="mode terminal")
    ap.add_argument("--input", help="urutan angka, contoh: \"4 1 13 7\"")
    ap.add_argument("--file", help="baca urutan angka dari file teks")
    ap.add_argument("--out", help="simpan gambar tree (file .svg)")
    ap.add_argument("--non-strict", action="store_true", help="izinkan nilai sama (<=)")
    args = ap.parse_args()
    try:
        if args.cli or args.input or args.file:
            run_cli(args)
        else:
            run_gui()
    except (ValueError, OSError, TreeTooLarge) as e:
        sys.exit(f"Error: {e}")


if __name__ == "__main__":
    main()
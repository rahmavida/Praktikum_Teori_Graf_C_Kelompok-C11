"""
The Knight's Tour (papan catur 8 x 8) dengan pendekatan GRAF
(Tugas Praktikum - Teori Graph)

Ide :
  * Papan 8 x 8 dimodelkan sebagai graf: tiap KOTAK = simpul (64 simpul),
    dua kotak dihubungkan sisi jika kuda bisa melompat dari satu ke yang lain
  * Open tour   = Hamiltonian PATH  (semua kotak dikunjungi tepat sekali, boleh berakhir di mana saja)
  * Closed tour = Hamiltonian CYCLE (sama, tetapi kotak akhir menyerang kotak awal)
  * Pencarian  : DFS dengan aturan Warnsdorff (pilih kotak dengan derajat sisa terkecil)
                 + pemangkasan jalan buntu + percobaan ulang acak
  * Closed tour: dari open tour, ujung jalur "diputar" (rotasi Posa) sampai menempel ke kotak awal

Cara pakai:
  python knight_tour.py                          -> GUI (Tkinter)
  python knight_tour.py --cli                    -> mode terminal, input diketik manual
  python knight_tour.py --start a8               -> mode terminal, input dari argumen
  tambahan: --closed (closed tour), --out tour.svg (simpan gambar),
            --seed 3 (variasi rute lain), --all-starts (uji semua 64 kotak awal)

"""

import argparse
import random
import re
import sys
import time

N = 8                     # ukuran papan (tetap 8 x 8 sesuai soal)
TOTAL = N * N
ATTEMPT_BUDGET = 20_000   # batas simpul DFS per percobaan acak
MAX_ATTEMPTS = 3_000      # batas percobaan ulang
POSA_LIMIT = 300_000      # batas rotasi untuk menutup jalur jadi siklus
KNIGHT_MOVES = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]


# ----------------------------------------------------------------------
# 1. ALGORITMA
# ----------------------------------------------------------------------
class NoTour(Exception):
    pass


def knight_graph():
    """Daftar ketetanggaan graf kuda. Simpul = r * 8 + c (r = baris dari atas, c = kolom dari kiri)."""
    adj = [[] for _ in range(TOTAL)]
    for r in range(N):
        for c in range(N):
            for dr, dc in KNIGHT_MOVES:
                rr, cc = r + dr, c + dc
                if 0 <= rr < N and 0 <= cc < N:
                    adj[r * N + c].append(rr * N + cc)
    return adj


def square_name(sq):
    """Notasi catur: kolom huruf a-h, baris angka (1 = paling bawah, 8 = paling atas)."""
    r, c = divmod(sq, N)
    return f"{chr(ord('a') + c)}{N - r}"


def parse_square(text):
    """Terima notasi catur ('a8') atau 'baris,kolom' (1-8, dihitung dari kiri-atas, contoh '1,1')."""
    t = text.strip().lower()
    m = re.fullmatch(r"([a-z])\s*(\d+)", t)
    if m:
        c, r = ord(m.group(1)) - ord("a"), N - int(m.group(2))
    else:
        m = re.fullmatch(r"(\d+)\s*[,; ]\s*(\d+)", t)
        if not m:
            raise ValueError(f"Kotak awal '{text}' tidak valid. Pakai notasi catur a1-h8 (contoh: a8) "
                             "atau 'baris,kolom' (contoh: 1,1).")
        r, c = int(m.group(1)) - 1, int(m.group(2)) - 1
    if not (0 <= r < N and 0 <= c < N):
        raise ValueError(f"Kotak '{text}' berada di luar papan 8 x 8 (a1 sampai h8).")
    return r * N + c


def _dfs_path(adj, start, rng, budget):
    """DFS + aturan Warnsdorff + pemangkasan. Kembalikan jalur Hamilton, atau None bila anggaran simpul habis."""
    visited = [False] * TOTAL
    deg = [len(a) for a in adj]          # derajat = banyak tetangga yang belum dikunjungi
    path = [start]
    visited[start] = True
    for w in adj[start]:
        deg[w] -= 1
    count = [0]

    class _Budget(Exception):
        pass

    def dfs(cur):
        if len(path) == TOTAL:
            return True
        count[0] += 1
        if count[0] > budget:
            raise _Budget()
        cand = [v for v in adj[cur] if not visited[v]]
        rng.shuffle(cand)                     # pemutus seri acak
        cand.sort(key=lambda v: deg[v])       # Warnsdorff: derajat terkecil dulu
        for v in cand:
            visited[v] = True
            for w in adj[v]:
                deg[w] -= 1
            path.append(v)
            # pangkas: kotak belum dikunjungi yang tak punya tetangga sisa hanya boleh jadi kotak terakhir
            dead = sum(1 for w in adj[v] if not visited[w] and deg[w] == 0)
            if not (dead > 1 or (dead == 1 and TOTAL - len(path) > 1)):
                if dfs(v):
                    return True
            path.pop()
            for w in adj[v]:
                deg[w] += 1
            visited[v] = False
        return False

    try:
        return path if dfs(start) else None
    except _Budget:
        return None


def _close_path(adj, path, rng, limit):
    """Ubah jalur Hamilton jadi siklus dengan rotasi Posa (kotak awal tetap di tempat)."""
    start_nb = set(adj[path[0]])
    pos = {v: i for i, v in enumerate(path)}
    for _ in range(limit):
        if path[-1] in start_nb:
            return path
        opts = [v for v in adj[path[-1]] if pos[v] < TOTAL - 2]
        if not opts:
            return None
        i = pos[rng.choice(opts)]
        path[i + 1:] = path[i + 1:][::-1]      # balik ekor jalur -> ujung baru
        for k in range(i + 1, TOTAL):
            pos[path[k]] = k
    return None


def solve(start, closed=False, seed=0):
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 1000))
    adj, rng = knight_graph(), random.Random(seed)
    for attempt in range(1, MAX_ATTEMPTS + 1):
        path = _dfs_path(adj, start, rng, ATTEMPT_BUDGET)
        if path is None:
            continue
        if closed:
            path = _close_path(adj, path, rng, POSA_LIMIT)
            if path is None:
                continue
        return {"start": start, "closed": closed, "path": path, "attempts": attempt}
    raise NoTour("Tour tidak ditemukan dalam batas percobaan. Coba ubah --seed.")


def verify_tour(path, closed):
    """Pemeriksaan mandiri hasil: (valid?, keterangan)."""
    if len(path) != TOTAL or len(set(path)) != TOTAL:
        return False, "Ada kotak yang terlewat atau dikunjungi lebih dari sekali."
    pairs = list(zip(path, path[1:])) + ([(path[-1], path[0])] if closed else [])
    for a, b in pairs:
        (r1, c1), (r2, c2) = divmod(a, N), divmod(b, N)
        if sorted((abs(r1 - r2), abs(c1 - c2))) != [1, 2]:
            return False, f"Lompatan {square_name(a)} -> {square_name(b)} bukan gerakan kuda."
    msg = "64 kotak dikunjungi tepat satu kali, semua lompatan adalah gerakan kuda"
    return True, msg + (", kotak akhir menyerang kotak awal." if closed else ".")


# ----------------------------------------------------------------------
# 2. VISUALISASI
# ----------------------------------------------------------------------
LIGHT, DARK = "#fde3c3", "#d28b4a"
START_FILL, END_FILL, CUR_FILL = "#b7e1a1", "#f4b6b6", "#fff2a8"
BLACK, RED, GREY = "#111111", "#d62728", "#444444"
MARGIN, CELL = 34, 72


def _arrow(x0, y0, x1, y1, size):
    """Segitiga kepala panah di (x1, y1) searah (x0,y0) -> (x1,y1)."""
    dx, dy = x1 - x0, y1 - y0
    d = (dx * dx + dy * dy) ** 0.5 or 1.0
    ux, uy = dx / d, dy / d
    bx, by = x1 - ux * size, y1 - uy * size
    return [(x1, y1), (bx - uy * size / 2, by + ux * size / 2), (bx + uy * size / 2, by - ux * size / 2)]


def build_scene(path, closed, upto=None, numbers=True, knight=False):
    """Ubah papan + rute jadi daftar bentuk berkoordinat piksel
    (dipakai bersama oleh Canvas dan penyimpan SVG)."""
    k = TOTAL if upto is None else max(1, min(upto, TOTAL))
    size = N * CELL + 2 * MARGIN
    ctr = lambda sq: (MARGIN + (sq % N) * CELL + CELL / 2, MARGIN + (sq // N) * CELL + CELL / 2)

    full = k == TOTAL
    fills = {path[0]: START_FILL}
    if full and not closed:
        fills[path[-1]] = END_FILL
    if not full:
        fills[path[k - 1]] = CUR_FILL

    rects, lines, polys, circles, texts = [], [], [], [], []
    for r in range(N):
        for c in range(N):
            base = LIGHT if (r + c) % 2 == 0 else DARK
            rects.append((MARGIN + c * CELL, MARGIN + r * CELL, CELL, fills.get(r * N + c, base)))
    for i in range(N):
        texts.append((MARGIN + i * CELL + CELL / 2, size - MARGIN / 2, chr(ord("a") + i), 20, GREY, False, "c"))
        texts.append((MARGIN / 2, MARGIN + i * CELL + CELL / 2, str(N - i), 20, GREY, False, "c"))
    if numbers:
        for i in range(k):
            x, y = ctr(path[i])
            texts.append((x - CELL / 2 + 3, y - CELL / 2 + 2, str(i + 1), 15, "#3b2a14", False, "nw"))

    for i in range(k - 1):
        (x0, y0), (x1, y1) = ctr(path[i]), ctr(path[i + 1])
        lines.append((x0, y0, x1, y1, BLACK, 2.0, False))
    last = None
    if k >= 2:
        last = (*ctr(path[k - 2]), *ctr(path[k - 1]), BLACK)
    if closed and full:
        (x0, y0), (x1, y1) = ctr(path[-1]), ctr(path[0])
        lines.append((x0, y0, x1, y1, RED, 2.5, True))
        last = (x0, y0, x1, y1, RED)
    if last:
        polys.append((_arrow(*last[:4], 14), last[4]))
    sx, sy = ctr(path[0])
    circles.append((sx, sy, 8, BLACK))
    if knight:
        x, y = ctr(path[k - 1])
        texts.append((x, y, "\u265e", 50, BLACK, True, "c"))
    return {"w": int(size), "h": int(size), "rects": rects, "lines": lines,
            "polys": polys, "circles": circles, "texts": texts}


def draw_on_canvas(canvas, sc):
    canvas.delete("all")
    for x, y, s, fill in sc["rects"]:
        canvas.create_rectangle(x, y, x + s, y + s, fill=fill, outline="")
    for x0, y0, x1, y1, col, wd, dash in sc["lines"]:
        canvas.create_line(x0, y0, x1, y1, fill=col, width=wd, dash=(6, 4) if dash else None)
    for pts, col in sc["polys"]:
        canvas.create_polygon(*[v for p in pts for v in p], fill=col, outline=col)
    for x, y, r, col in sc["circles"]:
        canvas.create_oval(x - r, y - r, x + r, y + r, fill=col, outline="white")
    for x, y, text, size, col, bold, anchor in sc["texts"]:
        canvas.create_text(x, y, text=text, fill=col, anchor="nw" if anchor == "nw" else "center",
                           font=("Segoe UI Symbol" if text == "\u265e" else "Segoe UI", -size,
                                 "bold" if bold else "normal"))
    canvas.config(scrollregion=(0, 0, sc["w"], sc["h"]))


def scene_to_svg(sc):
    from html import escape
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{sc["w"]}" height="{sc["h"]}" '
         f'viewBox="0 0 {sc["w"]} {sc["h"]}">',
         '<rect width="100%" height="100%" fill="white"/>']
    for x, y, s, fill in sc["rects"]:
        p.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" fill="{fill}"/>')
    for x0, y0, x1, y1, col, wd, dash in sc["lines"]:
        p.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{col}" '
                 f'stroke-width="{wd}"' + (' stroke-dasharray="6 4"' if dash else "") + "/>")
    for pts, col in sc["polys"]:
        p.append(f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="{col}"/>')
    for x, y, r, col in sc["circles"]:
        p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{col}" stroke="white"/>')
    for x, y, text, size, col, bold, anchor in sc["texts"]:
        pos = ('text-anchor="start" dominant-baseline="hanging"' if anchor == "nw"
               else 'text-anchor="middle" dominant-baseline="central"')
        p.append(f'<text x="{x:.1f}" y="{y:.1f}" {pos} font-family="Arial, sans-serif" '
                 f'font-size="{size}" fill="{col}">{escape(text)}</text>')
    p.append("</svg>")
    return "\n".join(p)


# ----------------------------------------------------------------------
# 3. PEMROSESAN GABUNGAN & OUTPUT TEKS (dipakai CLI & GUI)
# ----------------------------------------------------------------------
def order_board_text(path):
    """Papan bernomor: angka = urutan kunjungan, baris paling atas = rank 8."""
    order = {sq: i + 1 for i, sq in enumerate(path)}
    head = "   " + " ".join(chr(ord("a") + c).rjust(2) for c in range(N))
    rows = [f"{N - r} |" + " ".join(str(order[r * N + c]).rjust(2) for c in range(N)) for r in range(N)]
    return "\n".join([head] + rows)


def moves_text(path, closed, per_row=8):
    names = [square_name(s) for s in path] + ([square_name(path[0])] if closed else [])
    rows = []
    for i in range(0, len(names), per_row):
        rows.append(f"{i + 1:>3}-{min(i + per_row, len(names)):<3} " + " -> ".join(names[i:i + per_row]))
    return "\n".join(rows)


def result_sections(res):
    path, closed = res["path"], res["closed"]
    ok, info = verify_tour(path, closed)
    r0, c0 = divmod(res["start"], N)
    return [
        ("Ukuran papan:", "8 x 8 (64 kotak)"),
        ("Kotak awal:", f"{square_name(res['start'])} (baris {r0 + 1}, kolom {c0 + 1} dari kiri-atas)"),
        ("Jenis tour:", "closed tour (Hamiltonian cycle)" if closed else "open tour (Hamiltonian path)"),
        ("Kotak akhir:", square_name(path[-1]) + (" (menyerang kotak awal)" if closed else "")),
        ("Banyak lompatan:", str(63 + (1 if closed else 0))),
        ("Verifikasi:", ("VALID. " if ok else "TIDAK VALID. ") + info),
        ("Percobaan pencarian:", str(res["attempts"])),
        ("Urutan kunjungan:", moves_text(path, closed)),
        ("Papan bernomor (angka = urutan kunjungan):", order_board_text(path)),
    ]


def format_result(res):
    out = []
    for head, body in result_sections(res):
        out.append(f"{head}\n{body}" if "\n" in body else f"{head} {body}")
    return "\n\n".join(out)


# ----------------------------------------------------------------------
# 4. MODE TERMINAL
# ----------------------------------------------------------------------
def check_all_starts(closed, seed):
    t0, good, bad = time.time(), 0, []
    for sq in range(TOTAL):
        try:
            res = solve(sq, closed, seed)
            if verify_tour(res["path"], closed)[0]:
                good += 1
            else:
                bad.append(square_name(sq))
        except NoTour:
            bad.append(square_name(sq))
    jenis = "closed" if closed else "open"
    print(f"Uji semua kotak awal, papan 8 x 8, {jenis} tour: {good} dari {TOTAL} kotak awal berhasil "
          f"({time.time() - t0:.2f} detik).")
    if bad:
        print("Gagal dari kotak: " + ", ".join(bad))


def run_cli(args):
    closed = args.closed
    if args.all_starts:
        check_all_starts(closed, args.seed)
        return
    if args.start is not None:
        start = parse_square(args.start)
    elif args.cli:
        start = parse_square(input("Kotak awal (a1-h8, contoh: a8, default a8): ") or "a8")
    else:
        start = 0
    if args.cli and not args.closed:
        closed = input("Jenis tour: [o]pen atau [c]losed? (default open): ").strip().lower().startswith("c")
    res = solve(start, closed, args.seed)
    print(format_result(res))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(scene_to_svg(build_scene(res["path"], res["closed"])))
        print(f"\nGambar rute disimpan ke {args.out}")


# ----------------------------------------------------------------------
# 5. MODE GUI (Tkinter) - kotak INPUT di atas, kotak OUTPUT di bawah
# ----------------------------------------------------------------------
def run_gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox

    BG_IN, BG_OUT = "#e8f1fb", "#eaf5e4"
    F_MONO, F_UI, F_BOLD = ("Consolas", 11), ("Segoe UI", 10), ("Segoe UI", 10, "bold")

    win = tk.Tk()
    win.title("The Knight's Tour (8 x 8)")
    win.geometry("900x820")
    win.configure(bg="#f2f2f2")
    state = {"res": None}

    # ---------------- INPUT ----------------
    f_in = tk.LabelFrame(win, text="  INPUT  ", font=("Segoe UI", 11, "bold"),
                         fg="#0b5394", bg=BG_IN, padx=12, pady=8)
    f_in.pack(fill="x", padx=12, pady=(12, 6))

    BOARD_PX, B_MARGIN = 280, 18          # papan mini: klik kotak untuk memilih kotak awal
    CELL_MINI = (BOARD_PX - 2 * B_MARGIN) / N
    board_cv = tk.Canvas(f_in, width=BOARD_PX, height=BOARD_PX, bg=BG_IN, highlightthickness=0)
    board_cv.pack(side="right", padx=(10, 0))

    left = tk.Frame(f_in, bg=BG_IN)
    left.pack(side="left", fill="both", expand=True)
    tk.Label(left, text="Kotak awal (a1 - h8, contoh: a8 atau 1,1):", font=F_UI, bg=BG_IN).pack(anchor="w")
    start_var = tk.StringVar(value="a8")
    entry = tk.Entry(left, textvariable=start_var, width=10, font=F_MONO)
    entry.pack(anchor="w", pady=6)
    tk.Label(left, text="Atau klik langsung salah satu kotak pada papan di kanan.",
             font=F_UI, bg=BG_IN, fg="#555555").pack(anchor="w")

    mode_var = tk.StringVar(value="open")
    mrow = tk.Frame(left, bg=BG_IN)
    mrow.pack(anchor="w", pady=(10, 6))
    tk.Radiobutton(mrow, text="Open tour", variable=mode_var, value="open",
                   font=F_UI, bg=BG_IN, activebackground=BG_IN).pack(side="left")
    tk.Radiobutton(mrow, text="Closed tour", variable=mode_var, value="closed",
                   font=F_UI, bg=BG_IN, activebackground=BG_IN).pack(side="left", padx=(6, 0))
    row = tk.Frame(left, bg=BG_IN)
    row.pack(anchor="w", pady=(4, 0))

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

    # ---------------- papan mini ----------------
    def draw_board(*_):
        board_cv.delete("all")
        try:
            sel = parse_square(start_var.get())
        except ValueError:
            sel = None
        m = B_MARGIN
        for r in range(N):
            for c in range(N):
                x0, y0 = m + c * CELL_MINI, m + r * CELL_MINI
                fill = START_FILL if r * N + c == sel else (LIGHT if (r + c) % 2 == 0 else DARK)
                board_cv.create_rectangle(x0, y0, x0 + CELL_MINI, y0 + CELL_MINI, fill=fill, outline="")
                if r * N + c == sel:
                    board_cv.create_text(x0 + CELL_MINI / 2, y0 + CELL_MINI / 2, text="\u265e", fill=BLACK,
                                         font=("Segoe UI Symbol", -26))
        for i in range(N):
            board_cv.create_text(m + i * CELL_MINI + CELL_MINI / 2, BOARD_PX - m / 2,
                                 text=chr(ord("a") + i), fill=GREY, font=("Segoe UI", -13))
            board_cv.create_text(m / 2, m + i * CELL_MINI + CELL_MINI / 2,
                                 text=str(N - i), fill=GREY, font=("Segoe UI", -13))

    def on_board_click(e):
        c, r = int((e.x - B_MARGIN) // CELL_MINI), int((e.y - B_MARGIN) // CELL_MINI)
        if 0 <= r < N and 0 <= c < N:
            start_var.set(square_name(r * N + c))
            process()

    # ---------------- aksi ----------------
    def process(_e=None):
        try:
            res = solve(parse_square(start_var.get()), mode_var.get() == "closed")
        except (ValueError, NoTour) as e:
            messagebox.showerror("Tidak bisa diproses", str(e))
            return
        state["res"] = res
        write(result_sections(res))

    def random_start():
        start_var.set(square_name(random.randrange(TOTAL)))
        process()

    def clear():
        state["res"] = None
        write([])
        entry.focus()

    def show_image():
        res = state["res"]
        if res is None:
            messagebox.showinfo("Info", "Klik Proses dulu.")
            return
        path, closed = res["path"], res["closed"]
        view = {"k": TOTAL, "playing": False, "job": None}
        sc0 = build_scene(path, closed)

        top = tk.Toplevel(win)
        top.title("Rute Knight's Tour  (garis hitam = lompatan kuda, merah putus-putus = kembali ke kotak awal)")
        top.geometry(f"{min(sc0['w'] + 30, 1000)}x{min(sc0['h'] + 110, 820)}")
        ctl = tk.Frame(top)
        ctl.pack(fill="x", padx=8, pady=6)
        sy = tk.Scrollbar(top)
        sy.pack(side="right", fill="y")
        sx = tk.Scrollbar(top, orient="horizontal")
        sx.pack(side="bottom", fill="x")
        cv = tk.Canvas(top, bg="white", yscrollcommand=sy.set, xscrollcommand=sx.set)
        cv.pack(fill="both", expand=True)
        sy.config(command=cv.yview)
        sx.config(command=cv.xview)

        numbers_var = tk.BooleanVar(value=True)
        speed_var = tk.IntVar(value=6)

        def redraw():
            k = view["k"]
            draw_on_canvas(cv, build_scene(path, closed, upto=k, numbers=numbers_var.get(), knight=k < TOTAL))

        def on_scale(v):
            view["k"] = int(float(v))
            redraw()

        def stop():
            view["playing"] = False
            play_btn.config(text="\u25b6 Animasi")
            if view["job"]:
                try:
                    top.after_cancel(view["job"])
                except tk.TclError:
                    pass
                view["job"] = None

        def tick():
            view["job"] = None
            if not view["playing"] or not top.winfo_exists():
                return
            if view["k"] >= TOTAL:
                stop()
                return
            scale.set(view["k"] + 1)
            view["job"] = top.after(int(1000 / speed_var.get()), tick)

        def toggle_play():
            if view["playing"]:
                stop()
                return
            if view["k"] >= TOTAL:
                scale.set(1)
            view["playing"] = True
            play_btn.config(text="\u23f8 Jeda")
            tick()

        def reset():
            stop()
            scale.set(TOTAL)

        def save_this():
            path_out = filedialog.asksaveasfilename(parent=top, defaultextension=".svg",
                                                    filetypes=[("SVG (buka di browser)", "*.svg")])
            if path_out:
                with open(path_out, "w", encoding="utf-8") as f:
                    f.write(scene_to_svg(build_scene(path, closed, numbers=numbers_var.get())))

        play_btn = tk.Button(ctl, text="\u25b6 Animasi", command=toggle_play, font=F_BOLD, padx=8)
        play_btn.pack(side="left")
        tk.Button(ctl, text="Tampil penuh", command=reset, font=F_UI, padx=8).pack(side="left", padx=4)
        tk.Label(ctl, text="Langkah:", font=F_UI).pack(side="left", padx=(10, 2))
        scale = tk.Scale(ctl, from_=1, to=TOTAL, orient="horizontal", length=220, command=on_scale)
        scale.set(TOTAL)
        scale.pack(side="left")
        tk.Label(ctl, text="Kecepatan:", font=F_UI).pack(side="left", padx=(10, 2))
        tk.Scale(ctl, from_=1, to=30, orient="horizontal", length=90, variable=speed_var,
                 showvalue=False).pack(side="left")
        tk.Checkbutton(ctl, text="Nomor langkah", variable=numbers_var, command=redraw,
                       font=F_UI).pack(side="left", padx=8)
        tk.Button(ctl, text="Simpan SVG", command=save_this, font=F_UI, padx=8).pack(side="right")
        top.bind("<Destroy>", lambda e: stop() if e.widget is top else None)
        redraw()

    def save_image():
        res = state["res"]
        if res is None:
            messagebox.showinfo("Info", "Belum ada gambar yang bisa disimpan.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".svg",
                                            filetypes=[("SVG (buka di browser)", "*.svg")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(scene_to_svg(build_scene(res["path"], res["closed"])))

    def save_text():
        res = state["res"]
        if res is None:
            messagebox.showinfo("Info", "Belum ada hasil yang bisa disimpan.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Teks", "*.txt")])
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(format_result(res))

    def btn(parent, text, cmd, bold=False, **kw):
        return tk.Button(parent, text=text, command=cmd, font=F_BOLD if bold else F_UI,
                         padx=10, pady=3, **kw)

    btn(row, "Proses", process, bold=True, bg="#0b5394", fg="white").pack(side="left")
    btn(row, "Kotak awal acak", random_start).pack(side="left", padx=6)
    btn(row, "Hapus", clear).pack(side="left")

    bar = tk.Frame(f_out, bg=BG_OUT)
    bar.pack(fill="x", pady=(8, 0))
    btn(bar, "Tampilkan rute tour", show_image).pack(side="left")
    btn(bar, "Simpan gambar", save_image).pack(side="left", padx=6)
    btn(bar, "Simpan hasil (.txt)", save_text).pack(side="left")

    board_cv.bind("<Button-1>", on_board_click)
    start_var.trace_add("write", draw_board)
    draw_board()
    entry.bind("<Return>", process)
    entry.focus()
    process()
    win.lift()                               # munculkan jendela di depan (tidak tertutup jendela lain)
    win.attributes("-topmost", True)
    win.after(400, lambda: win.attributes("-topmost", False))
    win.mainloop()


# ----------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="The Knight's Tour 8 x 8 (open / closed) dengan pendekatan graf")
    ap.add_argument("--cli", action="store_true", help="mode terminal")
    ap.add_argument("--start", help="kotak awal a1-h8, contoh: a8 atau 1,1 (default: kiri-atas)")
    ap.add_argument("--closed", action="store_true", help="closed tour (kotak akhir menyerang kotak awal)")
    ap.add_argument("--seed", type=int, default=0, help="variasi rute (default 0)")
    ap.add_argument("--all-starts", action="store_true", help="uji tour dari semua 64 kotak awal")
    ap.add_argument("--out", help="simpan gambar rute (file .svg)")
    args = ap.parse_args()
    try:
        if args.cli or args.start or args.closed or args.all_starts or args.out:
            run_cli(args)
        else:
            run_gui()
    except (ValueError, OSError, NoTour) as e:
        sys.exit(f"Error: {e}")


if __name__ == "__main__":
    main()

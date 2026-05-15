"""
============================================================
  TUGAS REKURSIF — Visualisasi Animasi dengan Pygame
  1. N-Queens   (N-Ratu)
  2. Knight's Tour (Tur Kuda)
  3. Knapsack   (Masalah Tas)

  Jalankan: python tugas_rekursif_animasi.py
  Kebutuhan: pip install pygame
============================================================
"""

import pygame
import sys
import time

# ── Instalasi otomatis pygame jika belum ada ──────────────
try:
    import pygame
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pygame"])
    import pygame

# ── Konstanta warna & ukuran ──────────────────────────────
W, H = 1000, 700
FPS  = 60

# Palet warna
BG          = (15,  15,  20)
PANEL_BG    = (24,  24,  32)
PANEL_DARK  = (18,  18,  25)
BORDER      = (50,  50,  70)
WHITE       = (240, 240, 245)
GRAY        = (120, 120, 140)
LIGHT_SQ    = (240, 217, 181)
DARK_SQ     = (181, 136, 99)
COL_TRY     = (70,  130, 220)
COL_PLACED  = (56,  161, 105)
COL_CONFLICT= (220,  60,  60)
COL_SOLVED  = (45,  190, 120)
COL_KNIGHT  = (255, 185,  40)
COL_VISITED = (80,  200, 160)
COL_KNAP_IN = (56,  161, 105)
COL_KNAP_NO = (220,  60,  60)
COL_KNAP_TRY= (70,  130, 220)
COL_KNAP_SOL= (255, 185,  40)
ACCENT      = (100, 180, 255)
ACCENT2     = (255, 150,  80)
TEXT_DIM    = (100, 100, 120)

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Visualisasi Rekursif — N-Queens | Knight's Tour | Knapsack")
clock  = pygame.time.Clock()

# ── Font ──────────────────────────────────────────────────
def mfont(sz, bold=False):
    return pygame.font.SysFont("consolas,monospace", sz, bold=bold)

F_BIG   = mfont(28, True)
F_MED   = mfont(18, True)
F_SM    = mfont(14)
F_XS    = mfont(12)
F_TITLE = mfont(22, True)
F_PIECE = mfont(30, True)

# ══════════════════════════════════════════════════════════
#  ALGORITMA REKURSIF — penghasil "frame" langkah
# ══════════════════════════════════════════════════════════

# ── 1. N-Queens ───────────────────────────────────────────
def nq_is_safe(board, row, col):
    for i in range(row):
        if board[i] == col:             return False
        if abs(board[i]-col)==abs(i-row): return False
    return True

def nq_generate(n, max_solutions=3):
    """Hasilkan list frame animasi N-Queens."""
    frames = []
    board  = [-1]*n
    sols   = [0]

    def rec(row):
        if sols[0] >= max_solutions:
            return
        if row == n:
            sols[0] += 1
            frames.append({"t":"solved", "board":board[:], "sol":sols[0]})
            return
        for col in range(n):
            frames.append({"t":"try", "board":board[:], "row":row, "col":col})
            if nq_is_safe(board, row, col):
                board[row] = col
                frames.append({"t":"place", "board":board[:], "row":row, "col":col})
                rec(row+1)
                frames.append({"t":"back",  "board":board[:], "row":row, "col":col})
                board[row] = -1
            else:
                frames.append({"t":"conflict", "board":board[:], "row":row, "col":col})

    rec(0)
    frames.append({"t":"done", "board":board[:], "total":sols[0]})
    return frames

# ── 2. Knight's Tour ──────────────────────────────────────
KMX = [2, 1,-1,-2,-2,-1, 1, 2]
KMY = [1, 2, 2, 1,-1,-2,-2,-1]

def kt_onward(b, x, y, n):
    c = 0
    for i in range(8):
        nx, ny = x+KMX[i], y+KMY[i]
        if 0<=nx<n and 0<=ny<n and b[nx][ny]==-1:
            c += 1
    return c

def kt_solve(n, sr, sc):
    """Selesaikan Knight's Tour, kembalikan list koordinat path."""
    b = [[-1]*n for _ in range(n)]
    b[sr][sc] = 0
    def rec(x, y, mv):
        if mv == n*n:
            return True
        nexts = []
        for i in range(8):
            nx,ny = x+KMX[i],y+KMY[i]
            if 0<=nx<n and 0<=ny<n and b[nx][ny]==-1:
                nexts.append((nx,ny,kt_onward(b,nx,ny,n)))
        nexts.sort(key=lambda t:t[2])
        for nx,ny,_ in nexts:
            b[nx][ny]=mv
            if rec(nx,ny,mv+1): return True
            b[nx][ny]=-1
        return False
    ok = rec(sr, sc, 1)
    if not ok:
        return None
    path = [None]*(n*n)
    for r in range(n):
        for c in range(n):
            path[b[r][c]] = (r,c)
    return path

# ── 3. Knapsack ───────────────────────────────────────────
def ks_generate(items, target):
    """Hasilkan list frame animasi Knapsack."""
    frames  = []
    chosen  = []
    solved  = [False]

    def rec(idx, cur):
        if solved[0]: return
        frames.append({"t":"enter","idx":idx,"cur":cur,"chosen":chosen[:]})
        if cur == target:
            solved[0] = True
            frames.append({"t":"found","idx":idx,"cur":cur,"chosen":chosen[:]})
            return
        if idx >= len(items) or cur > target:
            frames.append({"t":"fail","idx":idx,"cur":cur,"chosen":chosen[:]})
            return
        # Masukkan item
        chosen.append(items[idx])
        frames.append({"t":"include","idx":idx,"cur":cur,"chosen":chosen[:],"item":items[idx]})
        rec(idx+1, cur+items[idx])
        if solved[0]: return
        chosen.pop()
        # Skip item
        frames.append({"t":"skip","idx":idx,"cur":cur,"chosen":chosen[:],"item":items[idx]})
        rec(idx+1, cur)

    rec(0, 0)
    if not solved[0]:
        frames.append({"t":"nofound","chosen":[]})
    return frames

# ══════════════════════════════════════════════════════════
#  HELPER GAMBAR
# ══════════════════════════════════════════════════════════

def draw_rect(surf, color, rect, radius=6, alpha=255, border=0, border_color=None):
    if alpha < 255:
        s = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
        pygame.draw.rect(s, (*color, alpha), (0,0,rect[2],rect[3]), border_radius=radius)
        surf.blit(s, (rect[0], rect[1]))
    else:
        pygame.draw.rect(surf, color, rect, border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surf, border_color, rect, border, border_radius=radius)

def draw_text(surf, text, font, color, cx, cy, anchor="center"):
    s = font.render(str(text), True, color)
    r = s.get_rect()
    if anchor == "center": r.center = (cx, cy)
    elif anchor == "topleft": r.topleft = (cx, cy)
    elif anchor == "midleft": r.midleft = (cx, cy)
    surf.blit(s, r)

def lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i]-a[i])*t) for i in range(3))

# ══════════════════════════════════════════════════════════
#  LAYAR MENU UTAMA
# ══════════════════════════════════════════════════════════

def draw_menu(hover_idx, tick):
    screen.fill(BG)
    # Header
    draw_rect(screen, PANEL_BG, (0, 0, W, 90))
    draw_text(screen,"VISUALISASI REKURSIF — ALGORITMA BACKTRACKING",
              F_TITLE, ACCENT, W//2, 30)
    draw_text(screen,"Animasi langkah-langkah rekursif secara visual",
              F_SM, GRAY, W//2, 58)
    pygame.draw.line(screen, BORDER, (0,90),(W,90), 1)

    cards = [
        ("♛","N-QUEENS","N-Ratu",
         "Tempatkan N ratu di papan NxN","tanpa saling serang","backtracking + pruning",
         (70,130,220),(40,90,180)),
        ("♞","KNIGHT'S TOUR","Tur Kuda",
         "Kuda mengunjungi tiap petak","tepat satu kali","Warnsdorff heuristic",
         (56,161,105),(30,110,75)),
        ("⬡","KNAPSACK","Masalah Tas",
         "Pilih barang untuk mencapai","berat target tepat","backtracking rekursif",
         (220,140,50),(160,95,20)),
    ]

    cw = 280; gap = 25; ox = (W - (cw*3+gap*2))//2
    for i,(icon,title,sub,desc1,desc2,algo,col,col_dk) in enumerate(cards):
        x = ox + i*(cw+gap); y = 130
        ch = 380
        is_hov = hover_idx == i
        pulse = 0.5 + 0.5*abs(((tick*0.02 + i*0.5) % 2) - 1)
        bg = lerp_color(PANEL_BG, col_dk, 0.15 if is_hov else 0.05)
        border_c = lerp_color(BORDER, col, 0.9 if is_hov else 0.3)
        draw_rect(screen, bg, (x,y,cw,ch), radius=12,
                  border=2, border_color=border_c)
        # Icon
        ic_surf = mfont(64).render(icon, True, col)
        screen.blit(ic_surf, (x+cw//2 - ic_surf.get_width()//2, y+24))
        # Title
        draw_text(screen, title, F_MED, col, x+cw//2, y+118)
        draw_text(screen, sub, F_SM, WHITE, x+cw//2, y+144)
        pygame.draw.line(screen, lerp_color(BORDER, col, 0.4),
                         (x+30, y+164),(x+cw-30, y+164), 1)
        draw_text(screen, desc1, F_XS, GRAY, x+cw//2, y+185)
        draw_text(screen, desc2, F_XS, GRAY, x+cw//2, y+204)
        # Algo badge
        bw = len(algo)*7+16
        bx = x+cw//2-bw//2
        draw_rect(screen, col_dk, (bx, y+230, bw, 24), radius=12)
        draw_text(screen, algo, F_XS, WHITE, x+cw//2, y+242)

        # Tombol Play
        btn_y = y + ch - 64
        btn_col = lerp_color(col_dk, col, pulse if is_hov else 0.3)
        draw_rect(screen, btn_col, (x+30, btn_y, cw-60, 44), radius=8)
        draw_text(screen, "▶  MULAI ANIMASI", F_SM, WHITE, x+cw//2, btn_y+22)

        # Nomor
        draw_text(screen, str(i+1), mfont(11), GRAY, x+12, y+12, "topleft")

    # Footer
    draw_text(screen, "Klik kartu untuk membuka | ESC keluar",
              F_XS, TEXT_DIM, W//2, H-20)

# ══════════════════════════════════════════════════════════
#  LAYAR SOAL 1 — N-QUEENS
# ══════════════════════════════════════════════════════════

class NQueensScene:
    def __init__(self, n=6):
        self.n       = n
        self.frames  = nq_generate(n, max_solutions=3)
        self.fidx    = 0
        self.paused  = False
        self.speed   = 4          # frame per detik animasi
        self.acc     = 0.0
        self.done    = False
        self.sol_count = 0
        self.log     = []
        self.tick    = 0
        self.board_x = 60
        self.board_y = 120
        self.cell    = min(72, (H-160)//n)

    def board_size(self): return self.n * self.cell

    def update(self, dt):
        self.tick += 1
        if self.paused or self.done: return
        self.acc += dt * self.speed
        if self.acc >= 1.0:
            self.acc = 0.0
            self.step()

    def step(self):
        if self.fidx >= len(self.frames):
            self.done = True; return
        f = self.frames[self.fidx]; self.fidx += 1
        self.board = f["board"]
        self.frame = f
        t = f["t"]
        if t == "solved":
            self.sol_count = f["sol"]
            self.add_log(f"✔ Solusi {f['sol']}: {f['board']}", COL_SOLVED)
        elif t == "place":
            self.add_log(f"  place({f['row']},{f['col']})", COL_PLACED)
        elif t == "back":
            self.add_log(f"  ← backtrack baris {f['row']}", COL_CONFLICT)
        elif t == "conflict":
            self.add_log(f"  ✗ konflik ({f['row']},{f['col']})", COL_CONFLICT)
        elif t == "done":
            self.done = True
            self.add_log(f"═ Selesai: {f['total']} solusi", ACCENT)

    def add_log(self, msg, col):
        self.log.append((msg, col))
        if len(self.log) > 16: self.log.pop(0)

    def draw(self):
        screen.fill(BG)
        self._draw_header()
        self._draw_board()
        self._draw_log()
        self._draw_controls()
        self._draw_legend()

    def _draw_header(self):
        draw_rect(screen, PANEL_BG, (0,0,W,70))
        draw_text(screen,"♛  N-QUEENS — BACKTRACKING REKURSIF",
                  F_TITLE,(70,130,220),W//2,22)
        draw_text(screen,f"Papan {self.n}×{self.n}  |  "
                         f"Solusi ditemukan: {self.sol_count}  |  "
                         f"Frame: {self.fidx}/{len(self.frames)}",
                  F_XS, GRAY, W//2, 50)
        pygame.draw.line(screen,BORDER,(0,70),(W,70),1)

    def _draw_board(self):
        n  = self.n
        cs = self.cell
        bx = self.board_x
        by = self.board_y
        f  = getattr(self,"frame",{"t":"","board":[-1]*n})

        # Label kolom
        for c in range(n):
            draw_text(screen, str(c), F_XS, GRAY, bx+c*cs+cs//2, by-14)
        # Label baris
        for r in range(n):
            draw_text(screen, str(r), F_XS, GRAY, bx-16, by+r*cs+cs//2)

        for r in range(n):
            for c in range(n):
                base = LIGHT_SQ if (r+c)%2==0 else DARK_SQ
                color= base
                t = f["t"]
                board = f["board"]
                if t in ("try","conflict") and r==f.get("row") and c==f.get("col"):
                    color = COL_TRY if t=="try" else COL_CONFLICT
                elif t=="solved":
                    if board[r]==c: color=COL_SOLVED
                elif board[r]==c:
                    color = COL_PLACED

                rx = bx+c*cs; ry = by+r*cs
                pygame.draw.rect(screen, color, (rx,ry,cs,cs))
                pygame.draw.rect(screen, BG,    (rx,ry,cs,cs),1)

                if board[r]==c:
                    tc = WHITE if color not in (LIGHT_SQ,DARK_SQ) else (50,50,50)
                    draw_text(screen,"♛", mfont(int(cs*0.55),True), tc,
                              rx+cs//2, ry+cs//2)

        # Border papan
        brd = n*cs
        pygame.draw.rect(screen,(80,80,100),(bx,by,brd,brd),2,border_radius=3)

    def _draw_log(self):
        lx = W-340; ly = 90
        draw_rect(screen, PANEL_BG, (lx,ly,320,460), radius=8,
                  border=1, border_color=BORDER)
        draw_text(screen,"LOG REKURSIF", F_SM,(70,130,220),lx+160,ly+18)
        pygame.draw.line(screen,BORDER,(lx+10,ly+34),(lx+310,ly+34),1)
        for i,(msg,col) in enumerate(self.log):
            yy = ly+46+i*26
            if yy > ly+450: break
            draw_text(screen, msg, F_XS, col, lx+12, yy, "topleft")

    def _draw_controls(self):
        y = H-56
        btns = [("◀◀ RESET","R",BORDER),
                ("⏸ PAUSE" if not self.paused else "▶ LANJUT","P",
                 (60,100,60) if self.paused else (80,80,40)),
                ("◀ STEP","LEFT",(50,70,100)),
                ("▶ STEP","RIGHT",(50,70,100)),
                ("ESC MENU","ESC",BORDER)]
        bw=130; gap=10; ox=(W-(bw*5+gap*4))//2
        for i,(label,key,col) in enumerate(btns):
            x=ox+i*(bw+gap)
            draw_rect(screen,col,(x,y,bw,38),radius=6,border=1,border_color=BORDER)
            draw_text(screen,label,F_XS,WHITE,x+bw//2,y+19)
        # Kecepatan
        draw_text(screen,f"Kecepatan: {self.speed}x",F_XS,GRAY,W-100,y+19)

    def _draw_legend(self):
        items=[("■ Mencoba",COL_TRY),("■ Ditempatkan",COL_PLACED),
               ("■ Konflik",COL_CONFLICT),("■ Solusi",COL_SOLVED)]
        x=self.board_x; y=self.board_y+self.board_size()+18
        for label,col in items:
            draw_text(screen,label,F_XS,col,x,y,"topleft")
            x+=140

    def handle_event(self,ev):
        if ev.type==pygame.KEYDOWN:
            if ev.key==pygame.K_p: self.paused=not self.paused
            elif ev.key==pygame.K_r:
                self.__init__(self.n); return
            elif ev.key==pygame.K_RIGHT: self.step()
            elif ev.key==pygame.K_LEFT:
                self.fidx=max(0,self.fidx-2); self.step()
            elif ev.key==pygame.K_UP:
                self.speed=min(30,self.speed+1)
            elif ev.key==pygame.K_DOWN:
                self.speed=max(1,self.speed-1)
            elif ev.key==pygame.K_ESCAPE: return "menu"
        return None

# ══════════════════════════════════════════════════════════
#  LAYAR SOAL 2 — KNIGHT'S TOUR
# ══════════════════════════════════════════════════════════

class KnightScene:
    def __init__(self, n=5, sr=0, sc=0):
        self.n   = n
        self.sr  = sr; self.sc = sc
        self.path= kt_solve(n, sr, sc)
        self.step = 0
        self.paused=False
        self.speed =3
        self.acc   =0.0
        self.done  =False
        self.log   =[]
        self.tick  =0
        self.cell  = min(80,(H-160)//n)
        self.bx    = 60; self.by=120

    def update(self,dt):
        self.tick+=1
        if self.paused or self.done: return
        self.acc+=dt*self.speed
        if self.acc>=1.0:
            self.acc=0.0
            self.advance()

    def advance(self):
        if self.path is None:
            self.done=True; return
        if self.step >= len(self.path):
            self.done=True
            self.add_log(f"✔ Tur selesai! {self.n*self.n} petak dikunjungi.",COL_SOLVED)
            return
        r,c = self.path[self.step]
        self.add_log(f"Langkah {self.step:>2}: ({r},{c})",COL_VISITED)
        self.step+=1

    def add_log(self,msg,col):
        self.log.append((msg,col))
        if len(self.log)>16: self.log.pop(0)

    def draw(self):
        screen.fill(BG)
        self._draw_header()
        self._draw_board()
        self._draw_log()
        self._draw_controls()
        self._draw_path_line()

    def _draw_header(self):
        draw_rect(screen,PANEL_BG,(0,0,W,70))
        draw_text(screen,"♞  KNIGHT'S TOUR — TUR KUDA BACKTRACKING",
                  F_TITLE,(56,161,105),W//2,22)
        st = "Selesai!" if self.done else f"Langkah {self.step}/{self.n*self.n}"
        draw_text(screen,f"Papan {self.n}×{self.n}  |  Mulai ({self.sr},{self.sc})  |  {st}",
                  F_XS,GRAY,W//2,50)
        pygame.draw.line(screen,BORDER,(0,70),(W,70),1)

    def _draw_board(self):
        n=self.n; cs=self.cell; bx=self.bx; by=self.by
        if self.path is None:
            draw_text(screen,"Tidak ada solusi dari posisi ini.",F_MED,COL_CONFLICT,
                      bx+n*cs//2,by+n*cs//2)
            return

        visited = {self.path[i]:i for i in range(self.step)}

        for r in range(n):
            for c in range(n):
                base  = LIGHT_SQ if (r+c)%2==0 else DARK_SQ
                color = base
                mv_no = visited.get((r,c),-1)
                is_cur= self.step>0 and (r,c)==self.path[self.step-1]
                if is_cur:            color=COL_KNIGHT
                elif mv_no>=0:        color=COL_VISITED
                rx=bx+c*cs; ry=by+r*cs
                pygame.draw.rect(screen,color,(rx,ry,cs,cs))
                pygame.draw.rect(screen,BG,(rx,ry,cs,cs),1)
                if is_cur:
                    draw_text(screen,"♞",mfont(int(cs*0.5),True),(50,30,0),
                              rx+cs//2,ry+cs//2)
                elif mv_no>=0:
                    draw_text(screen,str(mv_no),F_XS,(20,80,60),
                              rx+cs//2,ry+cs//2)

        pygame.draw.rect(screen,(80,80,100),(bx,by,n*cs,n*cs),2,border_radius=3)

    def _draw_path_line(self):
        if not self.path or self.step<2: return
        cs=self.cell; bx=self.bx; by=self.by
        pts=[(bx+c*cs+cs//2, by+r*cs+cs//2)
             for r,c in self.path[:self.step]]
        if len(pts)>1:
            pygame.draw.lines(screen,(255,185,40,120),False,pts,2)

    def _draw_log(self):
        lx=W-340; ly=90
        draw_rect(screen,PANEL_BG,(lx,ly,320,460),radius=8,
                  border=1,border_color=BORDER)
        draw_text(screen,"JEJAK LANGKAH",F_SM,(56,161,105),lx+160,ly+18)
        pygame.draw.line(screen,BORDER,(lx+10,ly+34),(lx+310,ly+34),1)
        for i,(msg,col) in enumerate(self.log):
            yy=ly+46+i*26
            if yy>ly+450: break
            draw_text(screen,msg,F_XS,col,lx+12,yy,"topleft")

    def _draw_controls(self):
        y=H-56
        btns=[("◀◀ RESET","R",BORDER),
              ("⏸ PAUSE" if not self.paused else "▶ LANJUT","P",
               (60,100,60) if self.paused else (80,80,40)),
              ("◀ STEP","LEFT",(50,70,100)),
              ("▶ STEP","RIGHT",(50,70,100)),
              ("ESC MENU","ESC",BORDER)]
        bw=130;gap=10;ox=(W-(bw*5+gap*4))//2
        for i,(label,key,col) in enumerate(btns):
            x=ox+i*(bw+gap)
            draw_rect(screen,col,(x,y,bw,38),radius=6,border=1,border_color=BORDER)
            draw_text(screen,label,F_XS,WHITE,x+bw//2,y+19)
        draw_text(screen,f"Kecepatan: {self.speed}x",F_XS,GRAY,W-100,y+19)

    def handle_event(self,ev):
        if ev.type==pygame.KEYDOWN:
            if ev.key==pygame.K_p:    self.paused=not self.paused
            elif ev.key==pygame.K_r:  self.__init__(self.n,self.sr,self.sc)
            elif ev.key==pygame.K_RIGHT: self.advance()
            elif ev.key==pygame.K_LEFT:
                self.step=max(0,self.step-1)
                self.log=[]
            elif ev.key==pygame.K_UP:    self.speed=min(20,self.speed+1)
            elif ev.key==pygame.K_DOWN:  self.speed=max(1,self.speed-1)
            elif ev.key==pygame.K_ESCAPE: return "menu"
        return None

# ══════════════════════════════════════════════════════════
#  LAYAR SOAL 3 — KNAPSACK
# ══════════════════════════════════════════════════════════

class KnapsackScene:
    ITEMS  = [2, 5, 6, 9, 12, 14, 20]
    TARGET = 30

    def __init__(self):
        self.frames  = ks_generate(self.ITEMS, self.TARGET)
        self.fidx    = 0
        self.paused  = False
        self.speed   = 4
        self.acc     = 0.0
        self.done    = False
        self.log     = []
        self.chosen  = []
        self.cur     = 0
        self.frame   = {"t":"","idx":0,"cur":0,"chosen":[]}
        self.tick    = 0
        self.found   = False

    def update(self,dt):
        self.tick+=1
        if self.paused or self.done: return
        self.acc+=dt*self.speed
        if self.acc>=1.0:
            self.acc=0.0
            self.step_frame()

    def step_frame(self):
        if self.fidx>=len(self.frames):
            self.done=True; return
        f=self.frames[self.fidx]; self.fidx+=1
        self.frame=f
        t=f["t"]
        self.chosen=f["chosen"]
        self.cur   =f.get("cur",0)
        if t=="include":
            self.add_log(f"  ✚ masukkan {f['item']} pon → total {self.cur+f['item']}",COL_KNAP_IN)
        elif t=="skip":
            self.add_log(f"  ⤼ skip item {f['item']} pon",GRAY)
        elif t=="backtrack":
            self.add_log(f"  ← backtrack hapus {f['item']} pon",COL_KNAP_NO)
        elif t=="found":
            self.found=True
            self.add_log(f"✔ SOLUSI! [{','.join(map(str,f['chosen']))}]={sum(f['chosen'])}pon",COL_SOLVED)
            self.done=True
        elif t=="nofound":
            self.add_log("✗ Tidak ada kombinasi yang tepat.",COL_CONFLICT)
            self.done=True

    def add_log(self,msg,col):
        self.log.append((msg,col))
        if len(self.log)>16: self.log.pop(0)

    def draw(self):
        screen.fill(BG)
        self._draw_header()
        self._draw_items()
        self._draw_knapsack()
        self._draw_bar()
        self._draw_log()
        self._draw_controls()

    def _draw_header(self):
        draw_rect(screen,PANEL_BG,(0,0,W,70))
        draw_text(screen,"⬡  KNAPSACK — BACKTRACKING REKURSIF",
                  F_TITLE,(220,140,50),W//2,22)
        total=sum(self.chosen)
        draw_text(screen,
            f"Barang: {self.ITEMS}  |  Target: {self.TARGET} pon  |  "
            f"Terpilih: {len(self.chosen)} barang = {total} pon",
            F_XS,GRAY,W//2,50)
        pygame.draw.line(screen,BORDER,(0,70),(W,70),1)

    def _draw_items(self):
        items=self.ITEMS; f=self.frame
        bw=74; gap=12
        total_w=len(items)*(bw+gap)-gap
        ox=(W-340-total_w)//2; oy=100
        draw_text(screen,"BARANG TERSEDIA",F_XS,(220,140,50),ox+total_w//2,oy-14)

        chosen_counts={}
        for v in self.chosen:
            chosen_counts[v]=chosen_counts.get(v,0)+1
        temp=dict(chosen_counts)

        for i,w in enumerate(items):
            rx=ox+i*(bw+gap); ry=oy
            bh=70
            in_chosen = temp.get(w,0)>0
            is_try    = f["t"]=="include" and f.get("idx")==i
            is_skip   = f["t"]=="skip"    and f.get("idx")==i
            is_fail   = f["t"]=="fail"    and f.get("idx")==i

            if in_chosen:
                col=COL_KNAP_IN; tc=WHITE
                temp[w]-=1
            elif is_try:
                col=COL_KNAP_TRY; tc=WHITE
            elif is_skip or is_fail:
                col=COL_KNAP_NO; tc=WHITE
            else:
                col=PANEL_DARK; tc=GRAY

            draw_rect(screen,col,(rx,ry,bw,bh),radius=8,border=1,border_color=BORDER)
            draw_text(screen,f"{w}",mfont(20,True),tc,rx+bw//2,ry+28)
            draw_text(screen,"pon",F_XS,
                      (200,255,200) if in_chosen else tc,rx+bw//2,ry+50)
            if in_chosen:
                draw_text(screen,"✔",F_XS,COL_SOLVED,rx+bw-10,ry+8,"topleft")

    def _draw_knapsack(self):
        chosen=self.chosen; target=self.TARGET
        kx=460; ky=110; kw=180; kh=260

        # Tas outline
        draw_rect(screen,PANEL_BG,(kx,ky,kw,kh),radius=12,border=2,
                  border_color=(220,140,50))
        draw_text(screen,"KNAPSACK",F_XS,(220,140,50),kx+kw//2,ky+14)

        # Bar pengisian
        total=sum(chosen)
        fill=min(1.0,total/target)
        bar_h=int((kh-50)*fill)
        bar_y=ky+kh-bar_h-10
        if bar_h>0:
            col=COL_SOLVED if total==target else (70,130,220)
            if total>target: col=COL_CONFLICT
            draw_rect(screen,col,(kx+10,bar_y,kw-20,bar_h),radius=6)
        draw_text(screen,f"{total}/{target} pon",F_SM,WHITE,kx+kw//2,ky+kh-24)

        # Daftar barang dalam tas
        if chosen:
            for i,v in enumerate(chosen[:8]):
                yy=ky+34+i*26
                if yy>ky+kh-40: break
                draw_rect(screen,COL_KNAP_IN,(kx+12,yy,kw-24,22),radius=4)
                draw_text(screen,f"  {v} pon",F_XS,WHITE,kx+22,yy+11,"midleft")

    def _draw_bar(self):
        total=sum(self.chosen); target=self.TARGET
        bx=60; by=420; bw=W-420; bh=36
        draw_rect(screen,PANEL_DARK,(bx,by,bw,bh),radius=8,border=1,border_color=BORDER)
        fill=max(0,min(1.0,total/target))
        fw=int((bw-4)*fill)
        if fw>0:
            col=COL_SOLVED if total==target else (70,130,220)
            if total>target: col=COL_CONFLICT
            draw_rect(screen,col,(bx+2,by+2,fw,bh-4),radius=7)
        draw_text(screen,f"{total} / {target} pon",F_SM,WHITE,bx+bw//2,by+bh//2)
        pct=int(fill*100)
        draw_text(screen,f"{pct}%",F_XS,GRAY,bx+bw+10,by+bh//2)
        draw_text(screen,"Pengisian Knapsack:",F_XS,GRAY,bx,by-16,"topleft")

        if self.found:
            draw_text(screen,
                      f"✔ Solusi: {self.chosen}  =  {sum(self.chosen)} pon",
                      F_SM,COL_SOLVED,W//2-170,by+56)

    def _draw_log(self):
        lx=W-340; ly=90
        draw_rect(screen,PANEL_BG,(lx,ly,320,460),radius=8,
                  border=1,border_color=BORDER)
        draw_text(screen,"LOG REKURSIF",F_SM,(220,140,50),lx+160,ly+18)
        pygame.draw.line(screen,BORDER,(lx+10,ly+34),(lx+310,ly+34),1)
        for i,(msg,col) in enumerate(self.log):
            yy=ly+46+i*26
            if yy>ly+450: break
            draw_text(screen,msg,F_XS,col,lx+12,yy,"topleft")

    def _draw_controls(self):
        y=H-56
        btns=[("◀◀ RESET","R",BORDER),
              ("⏸ PAUSE" if not self.paused else "▶ LANJUT","P",
               (60,100,60) if self.paused else (80,80,40)),
              ("◀ STEP","LEFT",(50,70,100)),
              ("▶ STEP","RIGHT",(50,70,100)),
              ("ESC MENU","ESC",BORDER)]
        bw=130;gap=10;ox=(W-(bw*5+gap*4))//2
        for i,(label,key,col) in enumerate(btns):
            x=ox+i*(bw+gap)
            draw_rect(screen,col,(x,y,bw,38),radius=6,border=1,border_color=BORDER)
            draw_text(screen,label,F_XS,WHITE,x+bw//2,y+19)
        draw_text(screen,f"Kecepatan: {self.speed}x",F_XS,GRAY,W-100,y+19)

    def handle_event(self,ev):
        if ev.type==pygame.KEYDOWN:
            if ev.key==pygame.K_p:    self.paused=not self.paused
            elif ev.key==pygame.K_r:  self.__init__()
            elif ev.key==pygame.K_RIGHT: self.step_frame()
            elif ev.key==pygame.K_LEFT:
                self.fidx=max(0,self.fidx-2); self.step_frame()
            elif ev.key==pygame.K_UP:    self.speed=min(30,self.speed+1)
            elif ev.key==pygame.K_DOWN:  self.speed=max(1,self.speed-1)
            elif ev.key==pygame.K_ESCAPE: return "menu"
        return None

# ══════════════════════════════════════════════════════════
#  LAYAR INPUT — pilihan N dan posisi awal
# ══════════════════════════════════════════════════════════

def input_screen(title, prompts, defaults):
    """
    Tampilkan layar input sederhana.
    prompts: list string, defaults: list nilai int
    Kembalikan list nilai int atau None jika ESC.
    """
    values = list(defaults)
    active = 0
    input_texts = [str(d) for d in defaults]
    clock2 = pygame.time.Clock()
    while True:
        screen.fill(BG)
        draw_rect(screen,PANEL_BG,(0,0,W,70))
        draw_text(screen, title, F_TITLE, ACCENT, W//2, 35)
        pygame.draw.line(screen,BORDER,(0,70),(W,70),1)

        ox=W//2-200; oy=150
        for i,(prompt,val) in enumerate(zip(prompts, input_texts)):
            y=oy+i*90
            is_act = i==active
            bc = ACCENT if is_act else BORDER
            draw_rect(screen,PANEL_DARK,(ox,y,400,60),radius=8,border=2 if is_act else 1,
                      border_color=bc)
            draw_text(screen,prompt,F_SM,GRAY if not is_act else ACCENT,ox+200,y-18)
            draw_text(screen,val,F_MED,WHITE,ox+200,y+30)

        draw_text(screen,"ENTER = Konfirmasi   |   ESC = Batal   |   TAB = Pindah kolom",
                  F_XS,GRAY,W//2,H-30)
        pygame.display.flip()
        clock2.tick(30)
        for ev in pygame.event.get():
            if ev.type==pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type==pygame.KEYDOWN:
                if ev.key==pygame.K_ESCAPE: return None
                elif ev.key==pygame.K_TAB: active=(active+1)%len(prompts)
                elif ev.key==pygame.K_RETURN:
                    try: return [int(t) for t in input_texts]
                    except: pass
                elif ev.key==pygame.K_BACKSPACE:
                    input_texts[active]=input_texts[active][:-1]
                elif ev.unicode.isdigit():
                    if len(input_texts[active])<3:
                        input_texts[active]+=ev.unicode

# ══════════════════════════════════════════════════════════
#  MAIN LOOP
# ══════════════════════════════════════════════════════════

def main():
    scene       = None
    state       = "menu"
    hover_idx   = -1
    tick        = 0
    prev_time   = time.time()

    while True:
        now = time.time()
        dt  = min(now - prev_time, 0.1)
        prev_time = now
        tick += 1

        # ── Events ──
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if state == "menu":
                if ev.type == pygame.MOUSEBUTTONDOWN:
                    mx,my = ev.pos
                    cw=280; gap=25; ox=(W-(cw*3+gap*2))//2
                    for i in range(3):
                        x=ox+i*(cw+gap)
                        if x<=mx<=x+cw and 130<=my<=510:
                            if i==0:
                                res = input_screen(
                                    "♛ N-QUEENS — Konfigurasi",
                                    ["Ukuran papan N (4-8):"],
                                    [6])
                                if res:
                                    n=max(4,min(8,res[0]))
                                    scene=NQueensScene(n); state="nq"
                            elif i==1:
                                res = input_screen(
                                    "♞ KNIGHT'S TOUR — Konfigurasi",
                                    ["Baris awal (0-4):","Kolom awal (0-4):"],
                                    [0,0])
                                if res:
                                    sr=max(0,min(4,res[0]))
                                    sc=max(0,min(4,res[1]))
                                    scene=KnightScene(5,sr,sc); state="kt"
                            elif i==2:
                                scene=KnapsackScene(); state="ks"
                if ev.type == pygame.MOUSEMOTION:
                    mx,my=ev.pos
                    cw=280;gap=25;ox=(W-(cw*3+gap*2))//2
                    hover_idx=-1
                    for i in range(3):
                        x=ox+i*(cw+gap)
                        if x<=mx<=x+cw and 130<=my<=510:
                            hover_idx=i
                if ev.type==pygame.KEYDOWN:
                    if ev.key==pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
                    elif ev.key in (pygame.K_1,pygame.K_KP1):
                        res=input_screen("♛ N-QUEENS",["Ukuran N (4-8):"],[6])
                        if res: scene=NQueensScene(max(4,min(8,res[0]))); state="nq"
                    elif ev.key in (pygame.K_2,pygame.K_KP2):
                        res=input_screen("♞ KNIGHT",["Baris (0-4):","Kolom (0-4):"],[0,0])
                        if res: scene=KnightScene(5,res[0],res[1]); state="kt"
                    elif ev.key in (pygame.K_3,pygame.K_KP3):
                        scene=KnapsackScene(); state="ks"
            else:
                result = scene.handle_event(ev)
                if result == "menu":
                    state="menu"; scene=None

        # ── Update ──
        if scene: scene.update(dt)

        # ── Draw ──
        if state == "menu":
            draw_menu(hover_idx, tick)
        elif scene:
            scene.draw()

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()
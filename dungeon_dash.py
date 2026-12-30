import tkinter as tk
from tkinter import messagebox
import random

CELL = 34
COLS, ROWS = 17, 13
W, H = COLS * CELL, ROWS * CELL

class DungeonGame:
    def __init__(self, root):
        self.root = root
        root.title("Dungeon Dash")
        root.resizable(False, False)
        root.configure(bg="#111827")

        top = tk.Frame(root, bg="#111827", padx=12, pady=10)
        top.pack(fill="x")
        tk.Label(top, text="DUNGEON DASH", font=("Segoe UI", 17, "bold"),
                 fg="#f8fafc", bg="#111827").pack(side="left")
        self.stats = tk.Label(top, font=("Segoe UI", 10, "bold"),
                              fg="#cbd5e1", bg="#111827")
        self.stats.pack(side="right")

        self.canvas = tk.Canvas(root, width=W, height=H, bg="#0b1220",
                                highlightthickness=0)
        self.canvas.pack(padx=12)
        bottom = tk.Frame(root, bg="#111827", padx=12, pady=10)
        bottom.pack(fill="x")
        self.status = tk.Label(bottom, text="Raccogli 8 tesori e raggiungi l'uscita. Evita i mostri!",
                               font=("Segoe UI", 10), fg="#e2e8f0", bg="#111827")
        self.status.pack(side="left")
        tk.Button(bottom, text="Nuova partita", command=self.new_game,
                  bg="#2563eb", fg="white", activebackground="#1d4ed8",
                  activeforeground="white", relief="flat", padx=10, pady=5,
                  font=("Segoe UI", 9, "bold")).pack(side="right")

        self.root.bind("<Up>", lambda e: self.move(0, -1))
        self.root.bind("<Down>", lambda e: self.move(0, 1))
        self.root.bind("<Left>", lambda e: self.move(-1, 0))
        self.root.bind("<Right>", lambda e: self.move(1, 0))
        self.root.bind("w", lambda e: self.move(0, -1))
        self.root.bind("s", lambda e: self.move(0, 1))
        self.root.bind("a", lambda e: self.move(-1, 0))
        self.root.bind("d", lambda e: self.move(1, 0))
        self.new_game()

    def new_game(self):
        self.walls = set()
        # Border and scattered obstacles
        for x in range(COLS):
            self.walls.add((x, 0)); self.walls.add((x, ROWS-1))
        for y in range(ROWS):
            self.walls.add((0, y)); self.walls.add((COLS-1, y))
        for _ in range(29):
            p = (random.randint(1, COLS-2), random.randint(1, ROWS-2))
            if p not in [(1,1), (COLS-2, ROWS-2)]:
                self.walls.add(p)

        self.player = (1, 1)
        self.exit = (COLS-2, ROWS-2)
        self.treasures = self.place_items(8, {self.player, self.exit})
        self.potions = self.place_items(3, {self.player, self.exit} | self.treasures)
        self.monsters = self.place_items(4, {self.player, self.exit} | self.treasures | self.potions)
        self.hp, self.score, self.turns, self.game_over = 3, 0, 0, False
        self.draw()
        self.set_status("Trova 8 tesori, poi raggiungi la porta verde. Frecce o WASD.")

    def place_items(self, count, excluded):
        items = set()
        while len(items) < count:
            p = (random.randint(1, COLS-2), random.randint(1, ROWS-2))
            if p not in self.walls and p not in excluded and p not in items:
                items.add(p)
        return items

    def set_status(self, text):
        self.status.config(text=text)

    def move(self, dx, dy):
        if self.game_over:
            return
        x, y = self.player
        nxt = (x+dx, y+dy)
        if nxt in self.walls:
            self.set_status("Muro! Cerca un altro passaggio.")
            return
        if nxt in self.monsters:
            self.monsters.remove(nxt)
            self.hp -= 1
            self.set_status("Hai sconfitto un mostro, ma ti ha ferito! -1 vita.")
            if self.hp <= 0:
                self.finish(False)
                return
        self.player = nxt
        self.turns += 1
        if nxt in self.treasures:
            self.treasures.remove(nxt)
            self.score += 100
            self.set_status("Tesoro trovato! +100 punti.")
        elif nxt in self.potions:
            self.potions.remove(nxt)
            self.hp = min(3, self.hp + 1)
            self.set_status("Pozione raccolta: +1 vita.")
        else:
            self.monster_turn()
        if self.player == self.exit:
            if not self.treasures:
                self.finish(True)
                return
            self.set_status(f"La porta è chiusa: ti mancano {len(self.treasures)} tesori.")
        self.draw()

    def monster_turn(self):
        px, py = self.player
        updated = set()
        for mx, my in self.monsters:
            choices = [(mx+1,my),(mx-1,my),(mx,my+1),(mx,my-1),(mx,my)]
            random.shuffle(choices)
            target = (mx,my)
            for q in choices:
                if q not in self.walls and q not in updated and q != self.exit:
                    # Monsters occasionally chase, but don't move too aggressively
                    if abs(q[0]-px)+abs(q[1]-py) <= abs(mx-px)+abs(my-py) or random.random() < .35:
                        target = q
                        break
            if target == self.player:
                self.hp -= 1
                self.set_status("Un mostro ti ha colpito! -1 vita.")
                target = (mx,my)
            updated.add(target)
        self.monsters = updated
        if self.hp <= 0:
            self.finish(False)

    def finish(self, won):
        self.game_over = True
        self.draw()
        if won:
            self.score += max(0, 300 - self.turns * 2)
            msg = f"Sei fuggito dal dungeon!\nPunteggio: {self.score}\nTurni: {self.turns}"
            self.set_status("VITTORIA! Premi Nuova partita per riprovare.")
        else:
            msg = f"Sei stato sconfitto.\nPunteggio: {self.score}\nTurni: {self.turns}"
            self.set_status("GAME OVER. Premi Nuova partita per riprovare.")
        messagebox.showinfo("Dungeon Dash", msg)

    def draw(self):
        c = self.canvas
        c.delete("all")
        for y in range(ROWS):
            for x in range(COLS):
                x1, y1 = x*CELL, y*CELL
                if (x,y) in self.walls:
                    color = "#334155"
                else:
                    color = "#172033" if (x+y)%2 else "#1b2940"
                c.create_rectangle(x1, y1, x1+CELL, y1+CELL,
                                   fill=color, outline="#263449")
        ex, ey = self.exit
        c.create_rectangle(ex*CELL+5, ey*CELL+5, (ex+1)*CELL-5, (ey+1)*CELL-5,
                           fill="#16a34a", outline="#86efac", width=2)
        for x,y in self.treasures:
            cx,cy=x*CELL+CELL/2,y*CELL+CELL/2
            c.create_oval(cx-8,cy-7,cx+8,cy+7,fill="#facc15",outline="#fef08a",width=2)
        for x,y in self.potions:
            cx,cy=x*CELL+CELL/2,y*CELL+CELL/2
            c.create_rectangle(cx-5,cy-8,cx+5,cy+8,fill="#38bdf8",outline="#bae6fd")
            c.create_rectangle(cx-3,cy-11,cx+3,cy-7,fill="#e0f2fe",outline="")
        for x,y in self.monsters:
            cx,cy=x*CELL+CELL/2,y*CELL+CELL/2
            c.create_oval(cx-11,cy-10,cx+11,cy+10,fill="#ef4444",outline="#fecaca",width=2)
            c.create_oval(cx-5,cy-3,cx-2,cy,fill="white",outline="")
            c.create_oval(cx+3,cy-3,cx+6,cy,fill="white",outline="")
        px,py=self.player
        cx,cy=px*CELL+CELL/2,py*CELL+CELL/2
        c.create_oval(cx-11,cy-11,cx+11,cy+11,fill="#60a5fa",outline="#dbeafe",width=2)
        self.stats.config(text=f"❤ {self.hp}/3    ◆ {8-len(self.treasures)}/8    Punti {self.score}    Turni {self.turns}")

if __name__ == "__main__":
    root = tk.Tk()
    DungeonGame(root)
    root.mainloop()

import datetime as dt
import json
import os
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from PIL import Image
from Cat_counter import CatCounter
from Json_MGMT import JsonMGMT
from entities.Entities import Entities
from minigames.minigames import Minigames
from convert.convert import Convert
from Graph import load_all_time_cats, draw_all_time_cats, draw_cats_sources, draw_minigame_pie
from Style import COLORS, CHART_COLORS

A4 = (8.27, 11.69)
# Every position below is a fraction of the page (0 = left / bottom, 1 = right / top)
MARGIN = 0.08
TABLE_ROW_HEIGHT = 0.021


class Report:
    ICON_PATH = "images/purrfect_idle.ico"
    UPGRADES_PATH = "entities/Upgrades.json"

    def __init__(self, cats: CatCounter, save: JsonMGMT) -> None:
        self.cats = cats
        self.save = save
        self.games = Minigames()
        self.created_at = dt.datetime.now()

    """
    Export
    """

    def export(self, parent: tk.Tk) -> None:
        """Ask where to save the PDF, write it, then offer to open it"""
        self.created_at = dt.datetime.now()
        path = filedialog.asksaveasfilename(parent=parent,
                                            title="Export report",
                                            defaultextension=".pdf",
                                            filetypes=[("PDF document", "*.pdf")],
                                            initialfile=f"purrfect_idle_report_{self.created_at:%Y-%m-%d}.pdf")
        if not path:  # the player cancelled the dialog
            return

        try:
            self.write(path)
        except Exception as error:
            messagebox.showerror("Export failed", f"Could not write the report:\n{error}", parent=parent)
            return

        if messagebox.askyesno("Report exported", f"Report saved to:\n{path}\n\nDo you want to open it now?",
                               parent=parent):
            self.open_file(path, parent)

    def write(self, path: str) -> None:
        """Write one page per section in the PDF"""
        pages = [self.cover_page(), self.statistics_page(), self.progression_page(), self.minigames_page()]
        metadata = {
            "Title": "Purrfect Idle - Game Report",
            "Author": "Purrfect Idle",
            "Subject": "Player statistics",
            "Keywords": "Purrfect Idle, idle game, statistics, report",
            "CreationDate": self.created_at.astimezone(),
        }
        with PdfPages(path, metadata=metadata) as pdf:
            for number, page in enumerate(pages, start=1):
                self.add_footer(page, number, len(pages))
                pdf.savefig(page)

    @staticmethod
    def open_file(path: str, parent: tk.Tk) -> None:
        """Open the PDF with the default viewer of the computer"""
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except OSError as error:
            messagebox.showerror("Open failed", f"Could not open the report:\n{error}", parent=parent)

    """
    Layout helpers
    """

    @staticmethod
    def add_header(figure: Figure, title: str) -> None:
        figure.text(MARGIN, 0.94, title, fontsize=20, weight="bold")
        figure.add_artist(Line2D([MARGIN, 1 - MARGIN], [0.925, 0.925], color=COLORS['line'], linewidth=1))

    @staticmethod
    def add_section(figure: Figure, y: float, title: str, subtitle: str = "") -> None:
        figure.text(MARGIN, y, title, fontsize=13, weight="bold")
        if subtitle:
            figure.text(MARGIN, y - 0.022, subtitle, fontsize=9, color=COLORS['muted'])

    def add_footer(self, figure: Figure, number: int, total: int) -> None:
        figure.add_artist(Line2D([MARGIN, 1 - MARGIN], [0.05, 0.05], color=COLORS['line'], linewidth=1))
        figure.text(MARGIN, 0.03, f"Purrfect Idle - Report of {self.created_at:%Y-%m-%d %H:%M}",
                    fontsize=8, color=COLORS['muted'])
        figure.text(1 - MARGIN, 0.03, f"Page {number} / {total}", fontsize=8, color=COLORS['muted'], ha="right")

    @staticmethod
    def add_table(figure: Figure, top: float, header: list, rows: list, col_widths: list) -> float:
        """Draw a table whose top edge is at `top`, return the y of its bottom edge"""
        height = (len(rows) + 1) * TABLE_ROW_HEIGHT
        axes = figure.add_axes((MARGIN, top - height, 1 - 2 * MARGIN, height))
        axes.axis("off")
        table = axes.table(cellText=rows, colLabels=header, colWidths=col_widths, cellLoc="left", colLoc="left", bbox=(0, 0, 1, 1))
        table.auto_set_font_size(False)
        table.set_fontsize(9)
        for (row, _), cell in table.get_celld().items():
            cell.set_edgecolor(COLORS['border'])
            cell.PAD = 0.04
            if row == 0:
                cell.set_facecolor(COLORS['accent'])
                cell.set_text_props(weight="bold")
            else:
                # Every other row in light lilac so long tables stay readable
                cell.set_facecolor(COLORS['highlight'] if row % 2 == 0 else COLORS['card'])
        return top - height

    @staticmethod
    def add_empty_message(axes, message: str) -> None:
        axes.axis("off")
        axes.text(0.5, 0.5, message, ha="center", color=COLORS['muted'])

    """
    Pages
    """

    def key_figures(self) -> list:
        return [
            ("Current cats", self.cats.get_cats().strip()),
            ("Cats per second", self.cats.get_cats_per_second().strip()),
            ("All time cats", self.cats.get_total_cats().strip()),
            ("Nyan Cats clicked", str(self.cats.get_nyancat_clicked())),
        ]

    def cover_page(self) -> Figure:
        figure = Figure(figsize=A4)
        left, right = 0.16, 1 - MARGIN

        # Lilac band along the left edge, like the accent of the game
        figure.add_artist(Rectangle((0, 0), 0.06, 1, facecolor=COLORS['accent'], edgecolor="none", zorder=-1))

        icon_size = 0.12
        icon_axes = figure.add_axes((left, 0.8, icon_size, icon_size * A4[0] / A4[1]))  # square on A4
        icon_axes.imshow(Image.open(self.ICON_PATH).convert("RGBA"))
        icon_axes.axis("off")

        figure.text(left, 0.72, "Purrfect Idle", fontsize=34, weight="bold")
        figure.add_artist(Line2D([left, left + 0.2], [0.705, 0.705], color=COLORS['accent_dark'], linewidth=3))
        figure.text(left, 0.665, "Game report", fontsize=16, color=COLORS['muted'])
        figure.text(left, 0.64, f"{self.created_at:%d %B %Y, %H:%M}", fontsize=10, color=COLORS['muted'])

        # The all time cats are the hero of the page, the other numbers come as a list below
        figures = self.key_figures()
        _, all_time_cats = figures.pop(2)
        figure.text(left, 0.53, "You have gathered", fontsize=13, color=COLORS['muted'])
        figure.text(left, 0.465, all_time_cats, fontsize=48, weight="bold", color=CHART_COLORS['primary'])
        figure.text(left, 0.435, "cats so far", fontsize=13, color=COLORS['muted'])

        for i, (label, value) in enumerate(figures):
            y = 0.33 - i * 0.055
            if i > 0:
                figure.add_artist(Line2D([left, right], [y + 0.03, y + 0.03], color=COLORS['line'], linewidth=1))
            figure.text(left, y, label, fontsize=12)
            figure.text(right, y, value, fontsize=12, weight="bold", ha="right")

        return figure

    def statistics_page(self) -> Figure:
        figure = Figure(figsize=A4)
        self.add_header(figure, "Statistics")

        self.add_section(figure, 0.885, "Cats")
        figures = self.key_figures()
        figures.insert(2, ("Cats per click", self.cats.get_cats_per_click().strip()))
        for i, (label, value) in enumerate(figures):
            y = 0.85 - i * 0.026
            figure.text(MARGIN, y, label, fontsize=10)
            figure.text(1 - MARGIN, y, value, fontsize=10, weight="bold", ha="right")

        self.add_section(figure, 0.69, "Entities")
        entities = Entities.get_entities()
        rows = [[entities[key]["name"], entity["amount_bought"], f"{self.cats.get_entity_cps(key).strip()}/s"]
                for key, entity in self.save.data["entities"].items()]
        bottom = self.add_table(figure, 0.675, ["Entity", "Quantity", "Cats per second"], rows, [0.4, 0.2, 0.4])

        self.add_section(figure, bottom - 0.04, "Upgrades bought")
        rows = self.upgrade_rows(entities)
        if not rows:
            figure.text(MARGIN, bottom - 0.07, "No upgrades bought yet.", fontsize=10, color=COLORS['muted'])
        else:
            self.add_table(figure, bottom - 0.055, ["Upgrade", "Effect", "Price"], rows, [0.3, 0.45, 0.25])

        return figure

    def upgrade_rows(self, entities: dict) -> list:
        with open(self.UPGRADES_PATH, encoding="utf-8") as file:
            upgrades = {upgrade["name"]: upgrade for upgrade in json.load(file)}

        rows = []
        for name in self.save.data["upgrades"]:
            upgrade = upgrades[name]
            if upgrade["type"] == "%entity_modifier":
                effect = f"+{upgrade['value']}% {entities[upgrade['entity']]['name']} cats/s"
            else:
                effect = f"+{upgrade['value']}% all cats/s"
            price = Convert.convert(upgrade["price"], upgrade["price_power_of_ten"]).strip()
            rows.append([name, effect, price])
        return rows

    def progression_page(self) -> Figure:
        figure = Figure(figsize=A4)
        self.add_header(figure, "Progression")

        self.add_section(figure, 0.885, "All time cats", "The total number of cats you gained.")
        axes = figure.add_axes((0.15, 0.56, 0.75, 0.27))
        timestamps, cats = load_all_time_cats(self.save)
        if len(timestamps) < 2:
            self.add_empty_message(axes, "Not enough data yet, keep playing!")
        else:
            draw_all_time_cats(axes, timestamps, cats)

        self.add_section(figure, 0.44, "Cat sources", "Where your cats come from.")
        axes = figure.add_axes((0.2, 0.15, 0.7, 0.23))
        sources = self.cats.cats_sources
        if sum(bucket["cats"] for bucket in sources.values()) == 0:
            self.add_empty_message(axes, "No cats earned yet, keep playing!")
        else:
            draw_cats_sources(axes, sources)

        return figure

    def minigames_page(self) -> Figure:
        figure = Figure(figsize=A4)
        self.add_header(figure, "Minigames")
        self.add_section(figure, 0.885, "Minigames ratio", "The ratio of WIN / LOSS / TIE in the different games.")

        for i, game in enumerate(self.games.get_minigames()):
            key = game.NAME.lower().replace(" ", "")
            stats = self.save.data["minigames"][key]
            values = [stats["win"], stats["lose"]]
            if game.HAS_TIE:
                values.append(stats["tie"])

            # 3 pies per row, each one square on A4
            x = MARGIN + (i % 3) * 0.29
            y = 0.62 - (i // 3) * 0.28
            axes = figure.add_axes((x, y, 0.25, 0.25 * A4[0] / A4[1]))
            axes.set_title(game.NAME)
            if sum(values) == 0:
                self.add_empty_message(axes, "No games played yet")
                continue
            draw_minigame_pie(axes, stats, game.HAS_TIE)

        return figure

import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
import matplotlib as mpl
from matplotlib import font_manager

# White and off-white everywhere, with a very light lilac as the only accent
COLORS: dict = {
    'bg': '#fafafa', 'card': '#ffffff', 'accent': '#dee2ff', 'accent_dark': '#cdd3f5',
    'highlight': '#eef0ff', 'tab': '#f2f2f2', 'button': '#f5f5f5', 'border': '#e5e5e5',
    'hover': '#ececec', 'line': '#e5e7eb',
    'text': '#1f2937', 'muted': '#6b7280',
    'buyable_text_bg': '#C8EACB', 'buyable_card_bg': '#C8EACB',
    'not_buyable_text_bg': '#ff9b9b', 'not_buyable_card_bg': '#ff9b9b',
    'not_buyable_upgrade_bg': '#e5e5e5',
}

# Chart marks need stronger colors than the pale UI lilac: indigo is the lilac family, the rest stay soft
CHART_COLORS: dict = {
    'primary': '#5c6bc0',
    'sources': ['#5c6bc0', '#26a69a', '#ec407a', '#ffa726'],
    'win': '#81c784', 'tie': '#bdbdbd', 'lose': '#e57373',
}

UI_FONTS: list = ['Segoe UI', 'SF Pro Text', 'Helvetica Neue', 'Cantarell', 'Noto Sans', 'Ubuntu', 'DejaVu Sans']

# Filled in by setup_style(), once the root window exists
FONTS: dict = {}


def pick_font(root: tk.Tk, names: list, size: int, weight: str = 'normal') -> tuple:
    """Use the first font family from names that this computer has"""
    available = tkfont.families(root)
    for name in names:
        if name in available:
            return name, size, weight
    return 'Segoe UI', size, weight


def setup_style(root: tk.Tk) -> None:
    """Colors and fonts for every ttk widget of the app"""
    # update() instead of reassigning, so modules that imported FONTS see the values
    FONTS.update({
        'title': pick_font(root, UI_FONTS, 18, 'bold'),
        'heading': pick_font(root, UI_FONTS, 13, 'bold'),
        'normal': pick_font(root, UI_FONTS, 11),
        'bold': pick_font(root, UI_FONTS, 11, 'bold'),
        'big_number': pick_font(root, UI_FONTS, 22, 'bold'),
        'small': pick_font(root, UI_FONTS, 9),
        'board': pick_font(root, UI_FONTS, 32, 'bold'),
    })

    style = ttk.Style(root)
    style.theme_use('clam')
    style.configure('.', background=COLORS['bg'], foreground=COLORS['text'], font=FONTS['normal'],
                    bordercolor=COLORS['border'], lightcolor=COLORS['bg'], darkcolor=COLORS['bg'])

    # labels
    style.configure('Title.TLabel', font=FONTS['title'])
    style.configure('Section.TLabel', font=FONTS['heading'])
    style.configure('Muted.TLabel', foreground=COLORS['muted'], font=FONTS['small'])
    style.configure('Number.TLabel', font=FONTS['big_number'])

    # cards
    style.configure('Card.TFrame', background=COLORS['card'], relief='solid', borderwidth=1,
                    bordercolor=COLORS['border'])
    style.configure('Card.TLabel', background=COLORS['card'])
    style.configure('CardTitle.TLabel', background=COLORS['card'], font=FONTS['bold'])
    style.configure('Number.Card.TLabel', background=COLORS['card'], font=FONTS['big_number'])
    style.configure('Muted.Card.TLabel', background=COLORS['card'], foreground=COLORS['muted'])

    # upgrade cards, green when buyable and red otherwise
    style.configure('Buyable.TFrame', background=COLORS['buyable_card_bg'], relief='solid', borderwidth=1,
                    bordercolor=COLORS['border'])
    style.configure('Buyable.TLabel', background=COLORS['buyable_text_bg'])
    style.configure('NotBuyable.TFrame', background=COLORS['not_buyable_card_bg'], relief='solid',
                    borderwidth=1, bordercolor=COLORS['border'])
    style.configure('NotBuyable.TLabel', background=COLORS['not_buyable_text_bg'])

    # upgrade buttons, colored when buyable and grey (with a black and white image) otherwise
    style.configure('Buyable.TButton', background=COLORS['buyable_card_bg'], bordercolor=COLORS['border'],
                    lightcolor=COLORS['buyable_card_bg'], darkcolor=COLORS['buyable_card_bg'])
    style.map('Buyable.TButton', background=[('active', COLORS['accent'])],
              lightcolor=[('active', COLORS['accent'])], darkcolor=[('active', COLORS['accent'])])
    style.configure('NotBuyable.TButton', background=COLORS['not_buyable_upgrade_bg'], bordercolor=COLORS['border'],
                    lightcolor=COLORS['not_buyable_upgrade_bg'], darkcolor=COLORS['not_buyable_upgrade_bg'])
    style.map('NotBuyable.TButton', background=[('active', COLORS['not_buyable_upgrade_bg'])],
              lightcolor=[('active', COLORS['not_buyable_upgrade_bg'])],
              darkcolor=[('active', COLORS['not_buyable_upgrade_bg'])])

    # buttons
    style.configure('TButton', padding=(12, 6), background=COLORS['button'],
                    bordercolor=COLORS['border'], lightcolor=COLORS['button'], darkcolor=COLORS['button'])
    style.map('TButton', background=[('active', COLORS['hover'])])
    style.configure('Accent.TButton', background=COLORS['accent'], foreground=COLORS['text'], font=FONTS['bold'],
                    bordercolor=COLORS['accent'], lightcolor=COLORS['accent'], darkcolor=COLORS['accent'])
    style.map('Accent.TButton', background=[('active', COLORS['accent_dark'])],
              lightcolor=[('active', COLORS['accent_dark'])], darkcolor=[('active', COLORS['accent_dark'])])
    # image-only clicker: no border and blends into the card in every state, the pulse is the click feedback
    style.configure('Image.TButton', padding=(8, 16), relief='flat', borderwidth=0,
                    background=COLORS['card'], bordercolor=COLORS['card'], focuscolor=COLORS['card'],
                    lightcolor=COLORS['card'], darkcolor=COLORS['card'])
    # Explicit card colour so the TButton hover/pressed colours are not inherited
    style.map('Image.TButton',
              background=[('pressed', COLORS['card']), ('active', COLORS['card'])],
              bordercolor=[('pressed', COLORS['card']), ('active', COLORS['card'])],
              lightcolor=[('pressed', COLORS['card']), ('active', COLORS['card'])],
              darkcolor=[('pressed', COLORS['card']), ('active', COLORS['card'])],
              relief=[('pressed', 'flat')])

    # nyancat bonus: floats above the app, no border so only the sprite shows, lilac glow on hover / click
    style.configure('Nyan.TFrame', background=COLORS['bg'])
    style.configure('Nyan.TButton', padding=4, relief='flat', borderwidth=0,
                    background=COLORS['bg'], bordercolor=COLORS['bg'], focuscolor=COLORS['bg'],
                    lightcolor=COLORS['bg'], darkcolor=COLORS['bg'])
    style.map('Nyan.TButton',
              background=[('pressed', COLORS['accent_dark']), ('active', COLORS['highlight'])],
              bordercolor=[('pressed', COLORS['accent_dark']), ('active', COLORS['highlight'])],
              lightcolor=[('pressed', COLORS['accent_dark']), ('active', COLORS['highlight'])],
              darkcolor=[('pressed', COLORS['accent_dark']), ('active', COLORS['highlight'])],
              focuscolor=[('pressed', COLORS['accent_dark']), ('active', COLORS['highlight'])],
              relief=[('pressed', 'flat')])

    # notebook tabs
    style.configure('TNotebook', background=COLORS['bg'], bordercolor=COLORS['line'])
    style.configure('TNotebook.Tab', background=COLORS['tab'], padding=(14, 6), bordercolor=COLORS['line'])
    style.map('TNotebook.Tab', background=[('selected', COLORS['bg']), ('active', COLORS['highlight'])])

    style.configure('TSeparator', background=COLORS['line'])
    root.configure(background=COLORS['bg'])

    apply_chart_style()


def apply_chart_style() -> None:
    """Matplotlib defaults matching the app, used by the Graphs window and the PDF report"""
    # Only keep the fonts matplotlib can find, so it doesn't log a warning for each missing one
    available = {font.name for font in font_manager.fontManager.ttflist}
    fonts = [name for name in UI_FONTS if name in available] or ['DejaVu Sans']

    mpl.rcParams.update({
        'font.family': 'sans-serif',
        'font.sans-serif': fonts,
        'text.color': COLORS['text'],
        'figure.facecolor': COLORS['card'],
        'savefig.facecolor': COLORS['card'],
        'axes.facecolor': COLORS['card'],
        'axes.edgecolor': COLORS['border'],
        'axes.labelcolor': COLORS['text'],
        'axes.titlecolor': COLORS['text'],
        'axes.titleweight': 'bold',
        'axes.spines.top': False,
        'axes.spines.right': False,
        'axes.prop_cycle': mpl.cycler(color=CHART_COLORS['sources']),
        'grid.color': COLORS['line'],
        'xtick.color': COLORS['muted'],
        'ytick.color': COLORS['muted'],
        'xtick.labelcolor': COLORS['text'],
        'ytick.labelcolor': COLORS['text'],
        'legend.frameon': False,
    })


def new_window(parent: tk.Tk, title: str) -> tk.Toplevel:
    """A popup window that follows the app colors"""
    window = tk.Toplevel(parent)
    window.title(title)
    window.transient(parent)
    window.configure(background=COLORS['bg'])
    return window

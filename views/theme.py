# ══════════════════════════════════════════════════════════════════════════════
#  THEME — Luxury Light Palette for Syila Buah Cashier
#  Warm ivory content + Deep Navy sidebar + Gold & Emerald accents
# ══════════════════════════════════════════════════════════════════════════════

# ── Backgrounds ────────────────────────────────────────────────────────────────
BG_PRIMARY   = "#F8F7F3"   # Warm ivory — main content area
BG_SIDEBAR   = "#1C1C3A"   # Deep indigo-navy — sidebar
BG_CARD      = "#FFFFFF"   # Pure white — cards
BG_INPUT     = "#F9FAFB"   # Light input field
BG_HOVER     = "#F3F4F6"   # Hover state on white
BG_DARK_CARD = "#232347"   # Dark card inside sidebar
BG_SIDEBAR_HOVER = "#2D2D5A"  # Sidebar button hover

# ── Accents ────────────────────────────────────────────────────────────────────
GOLD         = "#C9A84C"   # Primary gold accent
GOLD_HOVER   = "#B8933D"   # Gold on hover
GOLD_LIGHT   = "#FEF3C7"   # Gold tinted background
GOLD_TEXT    = "#92710A"   # Dark gold for text on light bg
SAPPHIRE     = "#2D6A9F"   # Secondary blue accent
SAPPHIRE_HV  = "#235580"   # Sapphire hover
SAPPHIRE_LT  = "#EFF6FF"   # Light blue background

# ── Status & Cashier Specifics ─────────────────────────────────────────────────
GREEN        = "#10B981"   # Emerald green for cash / success / active
GREEN_BG     = "#D1FAE5"   # Light green bg
GREEN_BORDER = "#A7F3D0"   # Light green border
GREEN_DARK   = "#059669"   # Dark green hover

RED          = "#EF4444"   # Red for cancel / stock alerts
RED_BG       = "#FEE2E2"   # Red bg
RED_BORDER   = "#FCA5A5"   # Red border
RED_DARK     = "#DC2626"   # Red hover

AMBER        = "#F59E0B"   # Amber for pending
AMBER_BG     = "#FEF3C7"   # Amber bg
AMBER_BORDER = "#FDE68A"   # Amber border

GRAY         = "#6B7280"   # Grey for inactive / non-active
GRAY_BG      = "#F3F4F6"   # Grey bg
GRAY_BORDER  = "#D1D5DB"   # Grey border

# ── Text ───────────────────────────────────────────────────────────────────────
TEXT_DARK    = "#111827"   # Primary body text
TEXT_MED     = "#374151"   # Secondary body text
TEXT_SUB     = "#6B7280"   # Subtle / helper text
TEXT_LIGHT   = "#9CA3AF"   # Disabled / placeholder
TEXT_SIDEBAR = "#CBD5E1"   # Sidebar navigation text
TEXT_ACTIVE  = "#FFFFFF"   # Active menu item text
TEXT_GOLD    = "#F5E6A3"   # Gold text on dark background

# ── Borders ────────────────────────────────────────────────────────────────────
BORDER_LIGHT  = "#E5E7EB"   # Standard card border
BORDER_MED    = "#D1D5DB"   # Form field border
BORDER_STRONG = "#9CA3AF"   # Focused field border
BORDER_SIDEBAR= "#2D2D60"   # Sidebar separator

# ── Font Sizes ─────────────────────────────────────────────────────────────────
FS_TITLE     = 22
FS_SUBTITLE  = 14
FS_BODY      = 12
FS_SMALL     = 10
FS_LABEL     = 11

# ── Corner Radius ──────────────────────────────────────────────────────────────
RADIUS_SM    = 6
RADIUS_MD    = 10
RADIUS_LG    = 14
RADIUS_XL    = 20

# ── Status Color Map ───────────────────────────────────────────────────────────
STATUS_COLORS = {
    "Menunggu Pembayaran": (AMBER,    AMBER_BG,   AMBER_BORDER),
    "Menunggu Verifikasi": (AMBER,    AMBER_BG,   AMBER_BORDER),
    "Diproses":           (SAPPHIRE, SAPPHIRE_LT, "#BFDBFE"),
    "Dikirim":            (GOLD,     GOLD_LIGHT,  "#FDE68A"),
    "Selesai":            (GREEN,    GREEN_BG,   GREEN_BORDER),
    "Dibatalkan":         (RED,      RED_BG,     RED_BORDER),
}

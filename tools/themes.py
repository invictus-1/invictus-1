"""The two themes. `dark` colours sit on lacquer or velvet, `marble` colours on white marble."""

CRIMSON = {
    "name": "crimson",
    "panels": "dark",  # hero, cards and feature
    "bg": ("#5a0a15", "#2a070c", "#080506"),
    "seal": ("#d81f34", "#98101f", "#43060e"),
    "gem": ("#ff8f95", "#e2263a", "#5c0712"), "facet": "#ffc2c4",
    "pattern": "#d22338", "halo": "#ff5a3c", "carve": "#2a0308", "ink": "#5c0712",
    "map": ("#0b0506", "#1c060a", "#a80f20", "#120405"), "foe": "#ff3d4e", "pulse": "#ff6b5a",
    "dust": ("#ffe9a8", "#f1c65a", "#ff6b5a"),
    "wordmark": ("#fff6d2", "#e2b551", "#9a6a1f", "#fbe09a", "#b98431"), "wordmark_edge": ("#fff0bd", .35, .6),
    "wordmark_shadow": ("#000", .7, 4),
    "dark": {"text": "#f3e6c8", "muted": "#c4ad84", "accent": "#ff8d87", "label": "#ff7a78", "kanji": "#ff5b62",
             "gold": "#d4a546", "quote": "#ffe9a8", "line": "#d4a546", "rule": "#ffe3a0", "dot": "#ffe9a8", "title": "url(#au)"},
}

IVORY = {
    "name": "ivory",
    "panels": "marble",
    "bg": ("#5b1e9c", "#35105f", "#180630"),
    "seal": ("#a04be6", "#6420ad", "#2c0a58"),
    "gem": ("#e6c4ff", "#9a3df0", "#36096b"), "facet": "#f3e2ff",
    "pattern": "#a35be0", "halo": "#ffce5c", "carve": "#1d0440", "ink": "#3c0d74",
    "map": ("#12042a", "#220a45", "#8b3fe0", "#12042a"), "foe": "#c983ff", "pulse": "#c983ff",
    "dust": ("#9a4be0", "#b983ee", "#d9a63a"),
    "wordmark": ("#a24ee8", "#6a1fb8", "#3f0c7a", "#7d2fce", "#4a1190"), "wordmark_edge": ("#c8922c", 1, 1.5),
    "wordmark_shadow": ("#4a2a78", .22, 4),
    "dark": {"text": "#f7efff", "muted": "#cdb6e6", "accent": "#e3c2ff", "label": "#dcb4ff", "kanji": "#e3c2ff",
             "gold": "#e2b551", "quote": "#ffe9a8", "line": "#e2b551", "rule": "#ffe3a0", "dot": "#ffe9a8", "title": "url(#au)"},
    "marble": {"text": "#2b1645", "muted": "#66547e", "accent": "#7d2fc4", "label": "#7d2fc4", "kanji": "#7d2fc4",
               "gold": "#84590a", "quote": "#5c1aa0", "line": "#b5852a", "rule": "#b07c1e", "dot": "#b07c1e", "title": "url(#ti)"},
}

THEMES = (CRIMSON, IVORY)

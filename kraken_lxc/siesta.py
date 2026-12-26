"""Mode sieste : coupe les LED RGB (ventilateurs + carte mère) jusqu'à réactivation.

L'état vit dans /var/lib/kraken-lxc/siesta : sa présence signifie « sieste ».
Contrairement au compteur de notifications (/run), il survit au redémarrage
du service comme de l'hôte : seule la commande `kl-siesta off` rallume les
LED. L'écran LCD du Kraken n'est pas concerné.
"""
from __future__ import annotations

import os
import time

STATE_DIR = "/var/lib/kraken-lxc"
STATE = f"{STATE_DIR}/siesta"


def active() -> bool:
    return os.path.exists(STATE)


def since() -> float | None:
    """Instant d'activation (mtime), ou None si la sieste est inactive."""
    try:
        return os.path.getmtime(STATE)
    except OSError:
        return None


def enable() -> bool:
    """Active la sieste. Retourne True si l'état a changé."""
    if active():
        return False
    os.makedirs(STATE_DIR, exist_ok=True)
    with open(STATE, "w") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S\n", time.localtime()))
    return True


def disable() -> bool:
    """Désactive la sieste. Retourne True si l'état a changé."""
    try:
        os.remove(STATE)
    except FileNotFoundError:
        return False
    return True


def level(fade: float, now: float | None = None) -> float:
    """Facteur 0..1 des LED : fondu de sortie après activation, puis 0."""
    now = time.time() if now is None else now
    t = since()
    if t is None:
        return 1.0
    x = min(1.0, max(0.0, (now - t) / max(0.1, fade)))
    return 1.0 - x * x * (3 - 2 * x)

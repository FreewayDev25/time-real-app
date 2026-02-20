WEEK_HOURS = 168.0          # 24 * 7
MARGIN_RATE = 0.20          # -20% sur le temps théorique
FRAGILE_THRESHOLD_H = 2.0   # < 2h réelles => "fragile"


def round_to_quarter_hour(hours: float) -> float:
    """Arrondit un nombre d'heures au quart d'heure (0.25 h)."""
    return round(hours * 4) / 4


def hours_to_hm(hours: float) -> str:
    """Convertit 36.25 -> '36h15' (heures supposées déjà arrondies au quart d'heure)."""
    total_minutes = int(round(hours * 60))
    h = total_minutes // 60
    m = total_minutes % 60
    return f"{h}h{m:02d}"


def compute_weekly_time(
    sleep_h_per_night: float,
    work_h_per_week: float,
    incompressible_h_per_week: float,
    fixed_constraints_h_per_week: float = 0.0,
) -> dict[str, float | int | str]:
    """
    Calcule :
      - temps libre théorique (sur 168h)
      - temps libre réel après marge (20%)
      - pourcentages sur 168h
      - clé de statut : saturated / not_exploitable / fragile / normal

    Les arrondis sont faits à la fin, mais le statut est déterminé sur les valeurs brutes
    pour éviter des incohérences dues à l'arrondi.
    """
    if WEEK_HOURS <= 0:
        raise ValueError("WEEK_HOURS must be > 0")

    for name, value in (
        ("sleep_h_per_night", sleep_h_per_night),
        ("work_h_per_week", work_h_per_week),
        ("incompressible_h_per_week", incompressible_h_per_week),
        ("fixed_constraints_h_per_week", fixed_constraints_h_per_week),
    ):
        if value < 0:
            raise ValueError(f"{name} must be >= 0")

    sleep_week = sleep_h_per_night * 7

    unavailable = (
        sleep_week
        + work_h_per_week
        + incompressible_h_per_week
        + fixed_constraints_h_per_week
    )

    theoretical = max(0.0, WEEK_HOURS - unavailable)
    real = max(0.0, theoretical * (1.0 - MARGIN_RATE))

    pct_theoretical = (theoretical / WEEK_HOURS) * 100
    pct_real = (real / WEEK_HOURS) * 100

    theoretical_r = round_to_quarter_hour(theoretical)
    real_r = round_to_quarter_hour(real)
    pct_theoretical_r = round(pct_theoretical)
    pct_real_r = round(pct_real)

    theoretical_hm = hours_to_hm(theoretical_r)
    real_hm = hours_to_hm(real_r)

    if theoretical == 0.0:
        message_key = "saturated"
    elif real == 0.0:
        message_key = "not_exploitable"
    elif real < FRAGILE_THRESHOLD_H:
        message_key = "fragile"
    else:
        message_key = "normal"

    return {
        "theoretical_hours": theoretical_r,
        "real_hours": real_r,
        "pct_theoretical": pct_theoretical_r,
        "pct_real": pct_real_r,
        "message_key": message_key,
        "theoretical_hm": theoretical_hm,
        "real_hm": real_hm,
    }
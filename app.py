import os
os.system('cls' if os.name == 'nt' else 'clear')

# import streamlit as st
# import yfinance as yf
# import numpy as np
# import matplotlib.pyplot as plt
# from scipy.optimize import curve_fit
# import json
# import time

# 1. Pagina-instellingen (Full screen / brede weergave)
# set_page_config(page_title="Koersanalyse", layout="wide")

SETTINGS_FILE = "koersanalyse_instellingen.json"


def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass

    return {
        "actief_fonds": "Bitcoin ($)",
        "actieve_ticker": "BTC-USD",
        "periode": "24 uur",
        "bevries": False,
        "target_aan": False,
        "target_waarde": 50000.0,
        "buigpunten_aan": False,
        "buiglijn_aan": False,
        "poly_aan": False,
        "poly_macht": 2,
        "weibull_aan": False,
        "weibull_k": 1.5
    }


def save_settings(settings):
    with open(SETTINGS_FILE, "w") as f:
        json.dump(settings, f, indent=4)


if "settings" not in st.session_state:
    st.session_state.settings = load_settings()

s = st.session_state.settings


# 2. Header en Aan/uit knop Bevries scherm
col_header, col_freeze, col_save = st.columns([6, 2, 2])

with col_header:
    st.header("Koersanalyse, selecteer een fonds")

with col_freeze:
    bevries = st.toggle(
        "Bevries scherm",
        value=s.get("bevries", False)
    )

with col_save:
    if st.button("Sla instellingen op"):
        save_settings(s)
        st.toast("Instellingen opgeslagen!")


# 3. Fondsenlijsten (Yahoo Finance tickers)

btc_fondsen = {
    "Bitcoin ($)": "BTC-USD",
    "Bitcoin (€)": "BTC-EUR"
}

aex_fondsen = {
    "AEX Index": "^AEX",
    "ABN AMRO": "ABN.AS",
    "Adyen": "ADYEN.AS",
    "Aegon": "AGN.AS",
    "Ahold Delhaize": "AD.AS",
    "AkzoNobel": "AKZA.AS",
    "ArcelorMittal": "MT.AS",
    "ASM International": "ASM.AS",
    "ASML": "ASML.AS",
    "ASR Nederland": "ASRNL.AS",
    "BE Semiconductor": "BESI.AS",
    "DSM-Firmenich": "DSFIR.AS",
    "Exor": "EXO.AS",
    "Heineken": "HEIA.AS",
    "IMCD": "IMCD.AS",
    "ING Groep": "INGA.AS",
    "KPN": "KPN.AS",
    "NN Group": "NN.AS",
    "Philips": "PHIA.AS",
    "Prosus": "PRX.AS",
    "Randstad": "RAND.AS",
    "RELX": "REN.AS",
    "Shell": "SHELL.AS",
    "UMG": "UMG.AS",
    "Unilever": "UNA.AS",
    "Wolters Kluwer": "WKL.AS"
}

ing_fondsen = {
    "ING Global Index Portfolio Dynamic B": "0P0001815G.F",
    "ING Global Index Portfolio Balanced B": "0P0001815E.F",
    "ING Global Index Portfolio Defensive B": "0P0001815C.F",
    "ING Global Index Portfolio Offensive B": "0P0001815I.F"
}

rabo_fondsen = {
    "Rabo Duurzaam Wereldwijd Aandelenfonds": "0P0000Y8L2.F",
    "Rabo Duurzaam Obligatiefonds": "0P0000Y8L0.F",
    "Rabo Beheerd Beleggen Actief": "0P00012W1Y.F",
    "Rabo Beheerd Beleggen Neutraal": "0P00012W1W.F",
    "Rabo Beheerd Beleggen Defensief": "0P00012W1U.F"
}


periodes_map = {
    "afgelopen minuut": ("1d", "1m"),
    "uur": ("1d", "1m"),
    "4 uur": ("1d", "5m"),
    "8 uur": ("1d", "5m"),
    "24 uur": ("1d", "15m"),
    "72 uur": ("5d", "30m"),
    "1 week": ("5d", "1h"),
    "1 maand": ("1mo", "1d"),
    "6 maanden": ("6mo", "1d"),
    "1 jaar": ("1y", "1d"),
    "5 jaar": ("5y", "1wk")
}


def select_btc():
    naam = st.session_state.sel_btc
    st.session_state.settings["actief_fonds"] = naam
    st.session_state.settings["actieve_ticker"] = btc_fondsen[naam]


def select_aex():
    naam = st.session_state.sel_aex
    st.session_state.settings["actief_fonds"] = naam
    st.session_state.settings["actieve_ticker"] = aex_fondsen[naam]


def select_ing():
    naam = st.session_state.sel_ing
    st.session_state.settings["actief_fonds"] = naam
    st.session_state.settings["actieve_ticker"] = ing_fondsen[naam]


def select_rabo():
    naam = st.session_state.sel_rabo
    st.session_state.settings["actief_fonds"] = naam
    st.session_state.settings["actieve_ticker"] = rabo_fondsen[naam]


# 4. De 5 keuzelijsten boven de grafiek plaatsen

k1, k2, k3, k4, k5 = st.columns(5)

with k1:
    st.selectbox(
        "Bitcoin ($ / €)",
        list(btc_fondsen.keys()),
        key="sel_btc",
        on_change=select_btc
    )

with k2:
    st.selectbox(
        "AEX & 25 AEX fondsen",
        list(aex_fondsen.keys()),
        key="sel_aex",
        on_change=select_aex
    )

with k3:
    st.selectbox(
        "ING Global Index Portfolio",
        list(ing_fondsen.keys()),
        key="sel_ing",
        on_change=select_ing
    )

with k4:
    st.selectbox(
        "RABO fondsen",
        list(rabo_fondsen.keys()),
        key="sel_rabo",
        on_change=select_rabo
    )

with k5:
    per_list = list(periodes_map.keys())

    per_idx = (
        per_list.index(s["periode"])
        if s["periode"] in per_list
        else per_list.index("24 uur")
    )

    gekozen_periode = st.selectbox(
        "Tijdsperiode",
        per_list,
        index=per_idx
    )


gekozen_fonds = st.session_state.settings["actief_fonds"]
ticker_symbol = st.session_state.settings["actieve_ticker"]


# 5. Schakelaars voor Targetlijn, Buigpunten,
# Buiglijn, Trendlijn en Weibull

st.markdown("---")

ctrl1, ctrl2, ctrl3, ctrl4, ctrl5 = st.columns(5)

with ctrl1:
    target_aan = st.toggle(
        "Targetlijn + Pieptoon (grijs)",
        value=s.get("target_aan", False)
    )

    target_waarde = st.number_input(
        "Target waarde",
        value=float(s.get("target_waarde", 50000.0)),
        step=10.0
    )

with ctrl2:
    buigpunten_aan = st.toggle(
        "Buigpunten 2e afgeleide (groen)",
        value=s.get("buigpunten_aan", False)
    )

with ctrl3:
    buiglijn_aan = st.toggle(
        "Korte buiglijn (zwart)",
        value=s.get("buiglijn_aan", False)
    )

with ctrl4:
    poly_aan = st.toggle(
        "Trendlijn tot 6e macht (rood)",
        value=s.get("poly_aan", False)
    )

    poly_macht = st.slider(
        "Macht (1 t/m 6)",
        1,
        6,
        int(s.get("poly_macht", 2))
    )

with ctrl5:
    weibull_aan = st.toggle(
        "Weibull trendlijn (geel)",
        value=s.get("weibull_aan", False)
    )

    weibull_k = st.number_input(
        "Variabele k",
        value=float(s.get("weibull_k", 1.5)),
        min_value=0.1,
        max_value=10.0,
        step=0.1
    )


# Instellingen direct opslaan voor volgende sessie

current_settings = {
    "actief_fonds": gekozen_fonds,
    "actieve_ticker": ticker_symbol,
    "periode": gekozen_periode,
    "bevries": bevries,
    "target_aan": target_aan,
    "target_waarde": target_waarde,
    "buigpunten_aan": buigpunten_aan,
    "buiglijn_aan": buiglijn_aan,
    "poly_aan": poly_aan,
    "poly_macht": poly_macht,
    "weibull_aan": weibull_aan,
    "weibull_k": weibull_k
}

st.session_state.settings = current_settings
save_settings(current_settings)


# 6. Werkelijke data ophalen via yfinance

yf_period, yf_interval = periodes_map[gekozen_periode]


@st.cache_data(ttl=9)
def fetch_data(ticker, period, interval):
    return yf.download(
        ticker,
        period=period,
        interval=interval,
        progress=False
    )


# Controle op ticker en periode bij bevriezen

cache_key = (ticker_symbol, yf_period, yf_interval)

if (
    not bevries
    or "cached_df" not in st.session_state
    or st.session_state.get("cached_key") != cache_key
):

    df = fetch_data(
        ticker_symbol,
        yf_period,
        yf_interval
    )

    if not df.empty:

        if gekozen_periode == "afgelopen minuut":
            df = df.tail(2)

        elif gekozen_periode == "uur":
            df = df.tail(60)

        elif gekozen_periode == "4 uur":
            df = df.tail(48)

        elif gekozen_periode == "8 uur":
            df = df.tail(96)

    st.session_state.cached_df = df
    st.session_state.cached_key = cache_key

else:
    df = st.session_state.cached_df


# 7. Statistieken en Gebiedsgrafiek tekenen

st.subheader(
    f"Geselecteerd fonds: {gekozen_fonds} ({ticker_symbol})"
)


if df.empty or len(df) < 2:

    st.warning(
        "Geen actuele koersdata beschikbaar voor dit fonds/tijdvak "
        "(beurs mogelijk gesloten of onvoldoende intradag-data)."
    )

else:

    close_prices = df["Close"].values.flatten()
    x = np.arange(len(close_prices))

    start_val = float(close_prices[0])
    high_val = float(np.max(close_prices))
    low_val = float(np.min(close_prices))
    last_val = float(close_prices[-1])

    pct_change = ((last_val / start_val) - 1) * 100

    # Kleurcodering: groen bij positief/gelijk, rood bij negatief

    kleur_hoofd = (
        "#16a34a"
        if pct_change >= 0
        else "#dc2626"
    )

    # Vermeld Start, Hoogste, Laagste,
    # Laatste en Rendement (%)

    m1, m2, m3, m4, m5 = st.columns(5)

    m1.metric("Start", f"{start_val:,.2f}")
    m2.metric("Hoogste", f"{high_val:,.2f}")
    m3.metric("Laagste", f"{low_val:,.2f}")
    m4.metric("Laatste", f"{last_val:,.2f}")

    m5.metric(
        "Rendement (%)",
        f"{pct_change:+.2f}%",
        delta=f"{pct_change:+.2f}%"
    )


    # Korte pieptoon als target wordt gehaald

    if target_aan and last_val >= target_waarde:

        st.success(
            f"Target van {target_waarde:,.2f} gehaald!"
        )

        st.components.v1.html(
            """
            <script>
            const ctx = new (
                window.AudioContext ||
                window.webkitAudioContext
            )();

            const osc = ctx.createOscillator();

            osc.type = 'sine';

            osc.frequency.setValueAtTime(
                880,
                ctx.currentTime
            );

            osc.connect(ctx.destination);

            osc.start();

            osc.stop(ctx.currentTime + 0.25);
            </script>
            """,
            height=0
        )


    # Gebiedsgrafiek (groen bij winst, rood bij verlies)

    fig, ax = plt.subplots(figsize=(14, 5))

    ax.plot(
        x,
        close_prices,
        color=kleur_hoofd,
        linewidth=2,
        label=gekozen_fonds
    )

    ax.fill_between(
        x,
        close_prices,
        low_val * 0.999,
        color=kleur_hoofd,
        alpha=0.22
    )


    # Targetlijn (kleur grijs)

    if target_aan:

        ax.axhline(
            y=target_waarde,
            color="grey",
            linestyle="--",
            linewidth=1.5,
            label=f"Target ({target_waarde:,.2f})"
        )


    # Buigpunten van de 2e afgeleide functie
    # & Korte buiglijn

    if (
        buigpunten_aan or buiglijn_aan
    ) and len(close_prices) >= 5:

        d1 = np.gradient(close_prices)
        d2 = np.gradient(d1)

        inflection_idx = np.where(
            np.diff(np.sign(d2))
        )[0]


        if buigpunten_aan and len(inflection_idx) > 0:

            ax.scatter(
                x[inflection_idx],
                close_prices[inflection_idx],
                color="green",
                s=65,
                zorder=5,
                label="Buigpunten (2e afgeleide)"
            )


        if buiglijn_aan and len(inflection_idx) > 0:

            for i, idx in enumerate(inflection_idx):

                dx = 1.5
                dy = d1[idx] * dx

                lbl = "Buiglijn" if i == 0 else None

                ax.plot(
                    [x[idx] - dx, x[idx] + dx],
                    [
                        close_prices[idx] - dy,
                        close_prices[idx] + dy
                    ],
                    color="black",
                    linewidth=2,
                    zorder=6,
                    label=lbl
                )


    # Trendlijn tot 6e macht (kleur rood)

    if poly_aan and len(close_prices) > poly_macht:

        coeffs = np.polyfit(
            x,
            close_prices,
            poly_macht
        )

        poly_y = np.polyval(
            coeffs,
            x
        )

        ax.plot(
            x,
            poly_y,
            color="red",
            linewidth=2,
            linestyle="-.",
            label=f"Trendlijn (macht {poly_macht})"
        )


    # Weibull trendlijn met variabele k (kleur geel)

    if weibull_aan and len(close_prices) >= 4:

        try:

            x_norm = (x + 1) / len(x)

            def weibull_func(t, a, b, lam):

                return a + b * (
                    1 - np.exp(
                        -((t / lam) ** weibull_k)
                    )
                )


            p0 = [
                low_val,
                max(high_val - low_val, 1e-5),
                0.5
            ]

            popt, _ = curve_fit(
                weibull_func,
                x_norm,
                close_prices,
                p0=p0,
                maxfev=5000
            )

            weibull_y = weibull_func(
                x_norm,
                *popt
            )

            ax.plot(
                x,
                weibull_y,
                color="gold",
                linewidth=2.5,
                label=f"Weibull trendlijn (k={weibull_k})"
            )

        except Exception:

            st.caption(
                "Weibull trendlijn kon niet worden berekend voor deze reeks."
            )


    # X-as labels

    tick_indices = np.linspace(
        0,
        len(x) - 1,
        min(8, len(x)),
        dtype=int
    )

    tick_labels = [
        df.index[i].strftime("%d-%m %H:%M")
        for i in tick_indices
    ]

    ax.set_xticks(tick_indices)
    ax.set_xticklabels(tick_labels)

    ax.set_ylabel("Koers")

    ax.grid(
        True,
        linestyle=":",
        alpha=0.6
    )

    ax.legend(loc="upper left")

    st.pyplot(fig)

    plt.close(fig)


# 8. Ververs iedere 10 seconden indien scherm niet bevroren is

if not bevries:

    time.sleep(10)

    st.rerun()

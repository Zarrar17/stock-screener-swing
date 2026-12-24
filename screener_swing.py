# -*- coding: utf-8 -*-
import os
import io
import datetime
import pytz
import requests
import yfinance as yf
import pandas as pd

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

# Filtered Fibonacci / Harmonic Grid Levels (> 97, excluding penny stock values 1 to 97)
GRID_LEVELS = [
    102, 110, 123, 144, 165, 178, 199, 233, 254, 264, 288, 322, 377, 398, 411, 432, 466,
    610, 631, 644, 665, 754, 843, 987, 1008, 1021, 1062, 1076, 1131, 1220, 1364, 1597,
    1618, 1631, 1652, 1686, 1741, 1830, 1974, 2207, 2484, 2505, 2518, 2539, 2573, 2628,
    2717, 2861, 3094, 3471, 4081
]

# Proximity tolerance: +/- 1.0%
TOLERANCE_PCT = 1.0

# Minimum stock price filter (excludes penny stocks below Rs. 97)
MIN_STOCK_PRICE = 97.0

# Custom Non-Bank Stocks (merged with live Nifty 500 non-financial stocks)
CUSTOM_NON_BANK_STOCKS = [
    "AARTIIND.NS", "ABB.NS", "ACE.NS", "AEGISLOG.NS", "AEGISVOPAK.NS", "AEROFLEX.NS",
    "AETHER.NS", "AFCONS.NS", "AFFLE.NS", "AKUMS.NS", "ALKALI-BE.NS", "ANTHEM.NS",
    "APEX.NS", "APLAPOLLO.NS", "APOLLOTYRE.NS", "ARE&M.NS", "ARIS.NS", "ASIANPAINT.NS",
    "ASTEC.NS", "ASTERDM.NS", "ASTRAL.NS", "ATGL.NS", "ATHERENERG.NS", "ATLANTAELE.NS",
    "ATUL.NS", "ATULAUTO.NS", "AUROPHARMA.NS", "AVANTIFEED.NS", "AZAD.NS", "BALKRISIND.NS",
    "BANCOINDIA.NS", "BATAINDIA.NS", "BBOX.NS", "BCLIND.NS", "BECTORFOOD.NS", "BELRISE.NS",
    "BERGEPAINT.NS", "BHEL.NS", "BIOCON.NS", "BLACKBUCK.NS", "BLEL.NS", "BLUESTONE.NS",
    "BONFIG.NS", "BOROLTD.NS", "BORORENEW.NS", "BPCL.NS", "BRIGADE.NS", "BRITANNIA.NS",
    "BSOFT.NS", "BUTTERFLY.NS", "CAPILLARY.NS", "CARBORUNIV.NS", "CARYSIL.NS", "CASTROLIND.NS",
    "CCL.NS", "CEWATER.NS", "CGPOWER.NS", "CHEMPLASTS.NS", "CIPLA.NS", "CLEAN.NS",
    "CLEANMAX.NS", "CLSEL.NS", "CMLL.NS", "CMSINFO.NS", "COFORGE.NS", "COHANCE.NS",
    "CONCOR.NS", "CROMPTON.NS", "CUMMINSIND.NS", "CYIENT.NS", "DABUR.NS", "DALBHARAT.NS",
    "DDEVPLSTIK.NS", "DEEPA.NS", "DEEPAKNTR.NS", "DELHIVERY.NS", "DENTA.NS", "DHOOTTRANS.NS",
    "DIGITIDE.NS", "DIXON.NS", "DMART.NS", "DOLLAR.NS", "DOMS.NS", "DPWIRES.NS",
    "ECLERX.NS", "EFCIL.NS", "EIDPARRY.NS", "EIEL.NS", "ELEVATE.NS", "EMAMILTD.NS",
    "EMIL.NS", "EMMVEE.NS", "ENCUBE.NS", "ENDURANCE.NS", "ENGINERSIN.NS", "EPACKPEB.NS",
    "EPAK.NS", "EPIGRAL.NS", "EPL.NS", "ESCORTS.NS", "ESDS.NS", "ETERNAL.NS",
    "EVEREADY.NS", "EXIDEIND.NS", "FACT.NS", "FERMENTA.NS", "FILATEX.NS", "FINCABLES.NS",
    "FINPIPE.NS", "FIRSTCRY.NS", "FLEXFO.NS", "FORTIS.NS", "FOSECOIND.NS", "FSL.NS",
    "GAIL.NS", "GALLANTT.NS", "GANDHAR.NS", "GANESHHOU.NS", "GLENMARK.NS", "GNA.NS",
    "GOACARBON.NS", "GOODLUCK.NS", "GOYALALUM-BE.NS", "GPIL.NS", "GRANULES.NS", "GRAPHITE.NS",
    "GREAVESCOT.NS", "GREENPANEL.NS", "GREENPLY.NS", "GSFC.NS", "GUJTHEM.NS", "GULPOLY.NS",
    "HAVELLS.NS", "HCLTECH.NS", "HEGAIM.NS", "HEGAM.NS", "HERANBA.NS", "HEROMOTOCO.NS",
    "HEXT.NS", "HIKAL.NS", "HINDALCO.NS", "HINDCOPPER.NS", "HINDZINC.NS", "HONASA.NS",
    "HSCL.NS", "HUHTAMAKI.NS", "IGL.NS", "IMFA.NS", "INDGN.NS", "INDIGOPNTS.NS",
    "INDOAMIN.NS", "INDOBORAX.NS", "INDOMIM.NS", "INNOVACAP.NS", "INOXGREEN.NS", "INTEGRIS.NS",
    "INTELLECT.NS", "IPCALAB.NS", "ISGEC.NS", "ITI.NS", "IVALUE.NS", "JAIBALAJI.NS",
    "JBMA.NS", "JINDALSAW.NS", "JINDALSTEL.NS", "JKCEMENT.NS", "JLHL.NS", "JNPR.NS",
    "JPPOWER.NS", "JSWSTEEL.NS", "JWL.NS", "JYOTHYLAB.NS", "JYOTICNC.NS", "KANDHAR.NS",
    "KANOHAR.NS", "KIRLOSENG.NS", "KMCSHIL.NS", "KOPRAN.NS", "KPIGREEN.NS", "KPITTECH.NS",
    "KPRMILL.NS", "KRBL.NS", "KSCL.NS", "KUSUMGAR.NS", "LAURUSLABS.NS", "LEMONTREE.NS",
    "LENSKART.NS", "LGEINDIA.NS", "LIBERTSHOE.NS", "LLOYDSENGG.NS", "LTFOODS.NS", "LUPIN.NS",
    "LXCHEM.NS", "MAITHANALL.NS", "MAMATA.NS", "MANINDS.NS", "MANKIND.NS", "MANUGRAPH.NS",
    "MARICO.NS", "MARINE.NS", "MAYURUNIQ.NS", "MEESHO.NS", "METROPOLIS.NS", "MGL.NS",
    "MIDHANI.NS", "MILKYMIST.NS", "MINDACORP.NS", "MMFL.NS", "MOLBIO.NS", "MOLDTECH.NS",
    "MOSCHIP.NS", "MOTHERSON.NS", "MVELECTRO.NS", "NATCOPHARM.NS", "NATIONALUM.NS", "NAUKRI.NS",
    "NAVINFLUOR.NS", "NEOGEN.NS", "NESTLEIND.NS", "NETLINK.NS", "NETWEB.NS", "NEWGEN.NS",
    "NOVAAGRI.NS", "NUVOCO.NS", "NYKAA.NS", "OBEROIRLTY.NS", "OIL.NS", "OLECTRA.NS",
    "ORIENTCABL.NS", "PAKKA.NS", "PARACABLES.NS", "PARADEEP.NS", "PERMAGN.NS", "PERSISTENT.NS",
    "PETRONET.NS", "PFOCUS.NS", "PGEL.NS", "PIDILITIND.NS", "PIIND.NS", "PITTIENG.NS",
    "PLATIND.NS", "POLYMED.NS", "POLYPLEX.NS", "PPLPHARMA.NS", "PRADPME.NS", "PRAKASH.NS",
    "PRASOLCHEM.NS", "PRECWIRE.NS", "PRICOLLTD.NS", "PRITI.NS", "PROTEAN.NS", "QUADFUTURE.NS",
    "RAJESHEXPO-BZ.NS", "RALLIS.NS", "RAMCOCEM.NS", "RAYMONDLSL.NS", "RCF.NS", "REDINGTON.NS",
    "REFEX.NS", "RELIANCE.NS", "RENTOMOJO.NS", "RHIM.NS", "RITES.NS", "RKFORGE.NS",
    "ROLEXRINGS.NS", "RPGLIFE.NS", "RRKABEL.NS", "RTNINDIA.NS", "RUBICON.NS", "S&SPOWER.NS",
    "SAILIFE.NS", "SAKSOFT.NS", "SAPPHIRE.NS", "SARDAEN.NS", "SBC.NS", "SBCL.NS",
    "SCHAEFFLER.NS", "SCHNEIDER.NS", "SCI.NS", "SENORES.NS", "SERVOTECH.NS", "SHIPROCKET.NS",
    "SHYAMMETL.NS", "SNOWMAN.NS", "SONACOMS.NS", "SONATSOFTW.NS", "SPARC.NS", "SPLPETRO.NS",
    "SSRETAIL.NS", "SSWL.NS", "STALLION.NS", "STARCEMENT.NS", "STEELXIND.NS", "STOVEKRAFT.NS",
    "STYL.NS", "SUBEXLTD.NS", "SUDEEPPHRM.NS", "SUMICHEM.NS", "SUNPHARMA.NS", "SUPREMEIND.NS",
    "SUTLEJTEX.NS", "SUZLON.NS", "SWANCORP.NS", "SWIGGY.NS", "SYMBIOTEC.NS", "SYNGENE.NS",
    "SYRMA.NS", "TARIL.NS", "TATACHEM.NS", "TATACOMM.NS", "TATACONSUM.NS", "TATAELXSI.NS",
    "TATATECH.NS", "TATVA.NS", "TCIEXP.NS", "TCS.NS", "TDPOWERSYS.NS", "TECHM.NS",
    "TECHNOCRAF.NS", "TEGA.NS", "TEJASNET.NS", "TEXMOPIPES.NS", "TIINDIA.NS", "TORNTPHARM.NS",
    "TREL.NS", "TRENT.NS", "TRIDENT.NS", "TRITURBINE.NS", "TTML.NS", "TVSMOTOR.NS",
    "UFLEX.NS", "UNIPARTS.NS", "USHAMART.NS", "VAIBHAVGBL.NS", "VBL.NS", "VIMTALABS.NS",
    "VINYLINDIA-BE.NS", "VIPIND.NS", "VMM.NS", "VOEPL.NS", "VOLTAS.NS", "VPRPL.NS",
    "WAAREEENER.NS", "WELCORP.NS", "WHIRLPOOL.NS", "WIPRO.NS", "YUKEN.NS", "ZENSARTECH.NS",
    "ZENTEC.NS"
]

def get_combined_non_bank_tickers():
    urls = [
        "https://nsearchives.nseindia.com/content/indices/ind_nifty500list.csv",
        "https://www.niftyindices.com/IndexConstituent/ind_nifty500list.csv"
    ]
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "text/csv,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
    }
    excluded_keywords = [
        "BANK", "FINANCE", "FINSERV", "FINANCIAL", "INSURANCE",
        "HOUSING", "CREDIT", "CAPITAL", "SECURITIES", "ASSET MANAGEMENT",
        "MUTHOOT", "MANAPPURAM", "INVESTMENT", "HOLDINGS"
    ]
    nifty_non_bank = []
    for url in urls:
        try:
            resp = requests.get(url, headers=headers, timeout=10)
            if resp.status_code == 200 and "Symbol" in resp.text:
                df = pd.read_csv(io.StringIO(resp.text))
                if "Industry" in df.columns:
                    df = df[~df["Industry"].astype(str).str.contains("Financial Services", case=False, na=False)]
                for _, row in df.iterrows():
                    sym = str(row["Symbol"]).strip()
                    comp = str(row.get("Company Name", "")).upper()
                    if not sym or sym == "DUMMYHDLVR":
                        continue
                    if any(word in comp for word in excluded_keywords):
                        continue
                    nifty_non_bank.append(f"{sym}.NS")
                if len(nifty_non_bank) > 50:
                    break
        except Exception:
            pass
    return sorted(set(nifty_non_bank + CUSTOM_NON_BANK_STOCKS))

def send_telegram(message):
    url = "https://" + "api.telegram.org/bot" + BOT_TOKEN + "/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"})

def check_grid_proximity(ticker, df, alerts):
    df = df.dropna(subset=["Close"])
    if df.empty:
        return

    curr_price = float(df["Close"].iloc[-1])
    if curr_price <= MIN_STOCK_PRICE:
        return

    # Find the closest grid level within +/- 1.0%
    closest_level = None
    min_abs_diff_pct = 999.0
    signed_diff_pct = 0.0

    for lvl in GRID_LEVELS:
        diff_pct = ((curr_price - lvl) / lvl) * 100.0
        abs_diff = abs(diff_pct)
        if abs_diff <= TOLERANCE_PCT and abs_diff < min_abs_diff_pct:
            min_abs_diff_pct = abs_diff
            closest_level = lvl
            signed_diff_pct = diff_pct

    if closest_level is not None:
        pos = "above" if signed_diff_pct >= 0 else "below"
        alerts.append((min_abs_diff_pct,
            f"🎯 *{ticker.replace('.NS', '')}*: Rs.{curr_price:.2f} | Near Level *{closest_level}* ({abs(signed_diff_pct):.2f}% {pos})"
        ))

def run_screener():
    ist = pytz.timezone("Asia/Kolkata")
    now_ist = datetime.datetime.now(ist)

    alerts = []
    tickers = get_combined_non_bank_tickers()

    # Fast 2-batch download of 2-day 15m data for latest price check
    batch_size = 300
    for i in range(0, len(tickers), batch_size):
        batch = tickers[i:i + batch_size]
        raw_data = yf.download(batch, period="2d", interval="15m", group_by="ticker", progress=False, threads=True)
        if raw_data.empty:
            continue
        avail = raw_data.columns.get_level_values(0)
        for ticker in batch:
            if ticker in avail:
                check_grid_proximity(ticker, raw_data[ticker], alerts)

    # Sort by tightest proximity (0.00% away first) and keep top 20
    alerts.sort(key=lambda x: x[0])
    top_alerts = [msg for _, msg in alerts[:20]]

    if top_alerts:
        header = f"📊 *Grid Level +/-1% Alert ({now_ist.strftime('%I:%M %p')})*

"
        send_telegram((header + "
".join(top_alerts))[:4000])
    else:
        send_telegram(f"ℹ️ *Grid Scan ({now_ist.strftime('%I:%M %p')})*: Scanned {len(tickers)} stocks — none within +/-1% of grid levels (> Rs.97).")

if __name__ == "__main__":
    run_screener()

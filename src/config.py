"""Every FRED series the dashboard uses. To add an indicator, add a line here."""

# Charts and saved data start here. Growth rates are calculated on the full
# history first, so nothing is lost at the start of the window.
START_DATE = "2010-01-01"

METRO_SERIES = {
    # Nonfarm jobs, thousands (SA)
    "DALL148NA": {"metro": "Dallas", "indicator": "jobs"},
    "HOUS448NA": {"metro": "Houston", "indicator": "jobs"},
    "KANS129NA": {"metro": "Kansas City", "indicator": "jobs"},
    # Unemployment rate (NSA)
    "DALL148URN": {"metro": "Dallas", "indicator": "unemployment"},
    "HOUS448URN": {"metro": "Houston", "indicator": "unemployment"},
    "KANS129URN": {"metro": "Kansas City", "indicator": "unemployment"},
    # Total permits (NSA)
    "DALL148BPPRIV": {"metro": "Dallas", "indicator": "permits_total"},
    "HOUS448BPPRIV": {"metro": "Houston", "indicator": "permits_total"},
    "KANS129BPPRIV": {"metro": "Kansas City", "indicator": "permits_total"},
    # 1-unit permits (NSA)
    "DALL148BP1FH": {"metro": "Dallas", "indicator": "permits_1unit"},
    "HOUS448BP1FH": {"metro": "Houston", "indicator": "permits_1unit"},
    "KANS129BP1FH": {"metro": "Kansas City", "indicator": "permits_1unit"},
    # FHFA home price index (NSA); Dallas excludes Fort Worth. Not charted yet.
    "ATNHPIUS19124Q": {"metro": "Dallas", "indicator": "home_prices"},
    "ATNHPIUS26420Q": {"metro": "Houston", "indicator": "home_prices"},
    "ATNHPIUS28140Q": {"metro": "Kansas City", "indicator": "home_prices"},
}

# "transform" controls what gets charted:
#   level = the number as published
#   yoy   = percent change from a year earlier
#   avg12 = trailing 12-month average
NATIONAL_SERIES = {
    # Rates, percent (daily)
    "DFF": {"section": "rates", "indicator": "Fed funds", "transform": "level"},
    "SOFR": {"section": "rates", "indicator": "SOFR", "transform": "level"},
    "DGS2": {"section": "rates", "indicator": "2Y Treasury", "transform": "level"},
    "DGS10": {"section": "rates", "indicator": "10Y Treasury", "transform": "level"},
    "DFII10": {"section": "rates", "indicator": "10Y real yield", "transform": "level"},
    # Macro (monthly, SA)
    "CPIAUCSL": {"section": "macro", "indicator": "CPI", "transform": "yoy"},
    "PCEPILFE": {"section": "macro", "indicator": "Core PCE", "transform": "yoy"},
    "CPILFESL": {"section": "macro", "indicator": "Core CPI", "transform": "yoy"},
    "PCEPI": {"section": "macro", "indicator": "PCE", "transform": "yoy"},
    "PAYEMS": {"section": "macro", "indicator": "Payrolls", "transform": "yoy"},
    "UNRATE": {"section": "macro", "indicator": "Unemployment", "transform": "level"},
    # CPI components, indexes (monthly, SA). Used by the contribution chart.
    "CUSR0000SAH1": {"section": "cpi", "indicator": "Shelter", "transform": "level"},
    "CUSR0000SASLE": {"section": "cpi", "indicator": "Core services", "transform": "level"},
    "CUSR0000SACL1E": {"section": "cpi", "indicator": "Core goods", "transform": "level"},
    "CPIUFDSL": {"section": "cpi", "indicator": "Food", "transform": "level"},
    "CPIENGSL": {"section": "cpi", "indicator": "Energy", "transform": "level"},
    # CRE credit: loans in $ billions (monthly), delinquency in percent (quarterly)
    "CREACBM027SBOG": {"section": "credit", "indicator": "Bank CRE loans", "transform": "yoy"},
    "DRCRELEXFACBS": {"section": "credit", "indicator": "CRE delinquency", "transform": "level"},
    # Net % of banks tightening CRE lending standards (quarterly)
    "SUBLPDRCSM": {"section": "standards", "indicator": "Multifamily", "transform": "level"},
    "SUBLPDRCSN": {"section": "standards", "indicator": "Nonresidential", "transform": "level"},
    "SUBLPDRCSC": {"section": "standards", "indicator": "Construction", "transform": "level"},
    # Buildings with 5+ units, thousands (monthly). Starts and completions are
    # annual rates; under construction is a count at a point in time.
    "HOUST5F": {"section": "supply", "indicator": "Starts", "transform": "avg12"},
    "COMPU5MUSA": {"section": "supply", "indicator": "Completions", "transform": "avg12"},
    "UNDCON5MUSA": {"section": "supply", "indicator": "Under construction", "transform": "level"},
    # Construction costs, producer price indexes (monthly, NSA)
    "WPU081": {"section": "costs", "indicator": "Lumber", "transform": "yoy"},
    "WPU1017": {"section": "costs", "indicator": "Steel", "transform": "yoy"},
    "WPU133": {"section": "costs", "indicator": "Concrete", "transform": "yoy"},
    "WPU137": {"section": "costs", "indicator": "Gypsum", "transform": "yoy"},
    "WPUIP231120": {"section": "costs", "indicator": "Multifamily inputs", "transform": "yoy"},
}

# BLS relative importance: each component's share of the CPI-U, in percent, as of
# December of that year. Not on FRED, so ADD A NEW ROW EACH FEBRUARY from:
# https://www.bls.gov/cpi/tables/relative-importance/home.htm
# Core services includes Shelter, so the other four sum to 100.
CPI_WEIGHTS = {
    2021: {"Food": 13.370, "Energy": 7.348, "Core goods": 21.699, "Core services": 57.583, "Shelter": 32.946},
    2022: {"Food": 13.531, "Energy": 6.921, "Core goods": 21.361, "Core services": 58.187, "Shelter": 34.413},
    2023: {"Food": 13.555, "Energy": 6.655, "Core goods": 18.891, "Core services": 60.899, "Shelter": 36.191},
    2024: {"Food": 13.691, "Energy": 6.216, "Core goods": 19.388, "Core services": 60.705, "Shelter": 35.483},
    2025: {"Food": 13.698, "Energy": 6.383, "Core goods": 19.176, "Core services": 60.744, "Shelter": 35.625},
}

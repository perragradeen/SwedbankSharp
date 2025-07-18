# CSV Aktieanalysator

Detta verktyg laddar en CSV-fil med aktiedata och lägger till en kolumn som visar vinst/förlust i % för aktier med samma antal sålda aktier.

## Funktioner

- ✅ Laddar CSV-filer med aktiedata
- ✅ Hoppar över felaktiga rader automatiskt
- ✅ Beräknar vinst/förlust i procent för aktier med samma antal sålda aktier
- ✅ Formaterar output för att kunna klistras in i kalkylark (Excel, Google Sheets, etc.)
- ✅ Sparar resultatet till en ny CSV-fil

## Användning

```bash
python3 csv_stock_analyzer.py <csv_fil> [avgränsare]
```

### Exempel:
```bash
# Med komma som avgränsare (standard)
python3 csv_stock_analyzer.py aktier.csv

# Med semikolon som avgränsare
python3 csv_stock_analyzer.py aktier.csv ";"

# Testa med exempelfilen
python3 csv_stock_analyzer.py exempel_aktier.csv
```

## CSV-format

Scriptet kan automatiskt identifiera kolumner med följande namn (svenska och engelska):

### Obligatoriska kolumner:
- **kurs/stock/aktie/symbol/ticker** - Aktiens symbol/namn
- **antal_sålda/antal_salda/sold_shares/antal/shares** - Antal sålda aktier

### Valfria kolumner:
- **köpkurs/kopkurs/buy_price/purchase_price** - Inköpspris per aktie
- **säljkurs/saljkurs/sell_price/sale_price** - Försäljningspris per aktie
- **vinst_förlust/vinst_forlust/profit_loss/resultat** - Vinst/förlust i kronor

## Exempel på CSV-format:

```csv
kurs,antal_sålda,köpkurs,säljkurs,vinst_förlust
AAPL,100,150.00,160.00,1000
GOOGL,100,2500.00,2600.00,10000
MSFT,50,300.00,320.00,1000
```

## Hur beräkningen fungerar

Scriptet beräknar vinst/förlust i procent för aktier som har samma antal sålda aktier:

1. **Om köpkurs och säljkurs finns:** `((säljkurs - köpkurs) / köpkurs) * 100`
2. **Om vinst/förlust i kronor och köpkurs finns:** `(vinst_förlust / (köpkurs * antal_sålda)) * 100`

## Output

Scriptet skapar:
1. En ny CSV-fil med suffix `_analyzed.csv`
2. Tab-separerad text som kan klistras in direkt i kalkylark
3. Konsolutskrift med resultat

## Felhantering

- Hoppar över rader med saknade eller ogiltiga data
- Visar antal rader som hoppades över
- Fortsätter bearbetning även om vissa rader är felaktiga

## Beroenden

- Python 3.x
- pandas
- numpy

Installera med:
```bash
python3 -m pip install pandas numpy --break-system-packages
```
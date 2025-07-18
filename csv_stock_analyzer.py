#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CSV Stock Analyzer
Laddar CSV-fil och lägger till en kolumn som visar vinst/förlust i % för aktier med samma antal sålda aktier.
Hoppar över felaktiga rader och formaterar för att kunna klistras in i kalkylark.
"""

import pandas as pd
import numpy as np
import sys
import os
from typing import Optional

def load_and_analyze_csv(file_path: str, delimiter: str = ',') -> Optional[pd.DataFrame]:
    """
    Laddar CSV-fil och analyserar aktiedata.
    
    Args:
        file_path: Sökväg till CSV-filen
        delimiter: Avgränsare i CSV-filen (standard: ',')
    
    Returns:
        DataFrame med analyserad data eller None om fel uppstod
    """
    try:
        # Läs CSV-fil med felhantering
        df = pd.read_csv(file_path, delimiter=delimiter, encoding='utf-8')
        
        # Visa original kolumnnamn
        print(f"Original kolumner: {list(df.columns)}")
        
        # Försök identifiera relevanta kolumner automatiskt
        # Vanliga kolumnnamn för aktiedata
        possible_columns = {
            'kurs': ['kurs', 'stock', 'aktie', 'symbol', 'ticker'],
            'antal_salda': ['antal_salda', 'antal_sålda', 'sold_shares', 'antal', 'shares'],
            'kopkurs': ['kopkurs', 'köpkurs', 'buy_price', 'inköpspris', 'purchase_price'],
            'saljkurs': ['saljkurs', 'säljkurs', 'sell_price', 'försäljningspris', 'sale_price'],
            'vinst_forlust': ['vinst_forlust', 'vinst_förlust', 'profit_loss', 'resultat', 'result']
        }
        
        # Mappa kolumner
        column_mapping = {}
        for standard_name, possible_names in possible_columns.items():
            for col in df.columns:
                if any(possible.lower() in col.lower() for possible in possible_names):
                    column_mapping[standard_name] = col
                    break
        
        print(f"Identifierade kolumner: {column_mapping}")
        
        # Kontrollera att vi har nödvändiga kolumner
        required_columns = ['kurs', 'antal_salda']
        missing_columns = [col for col in required_columns if col not in column_mapping]
        
        if missing_columns:
            print(f"Saknar nödvändiga kolumner: {missing_columns}")
            print("Tillgängliga kolumner:")
            for i, col in enumerate(df.columns):
                print(f"{i}: {col}")
            return None
        
        # Skapa en kopia av dataframe med standardiserade kolumnnamn
        result_df = df.copy()
        
        # Byt namn på kolumner till standardiserade namn
        rename_dict = {v: k for k, v in column_mapping.items()}
        result_df = result_df.rename(columns=rename_dict)
        
        # Rensa data och hoppa över felaktiga rader
        initial_rows = len(result_df)
        
        # Ta bort rader med NaN-värden i kritiska kolumner
        result_df = result_df.dropna(subset=['kurs', 'antal_salda'])
        
        # Konvertera numeriska kolumner
        numeric_columns = ['antal_salda', 'kopkurs', 'saljkurs', 'vinst_forlust']
        for col in numeric_columns:
            if col in result_df.columns:
                result_df[col] = pd.to_numeric(result_df[col], errors='coerce')
        
        # Ta bort rader där numeriska konverteringar misslyckades
        result_df = result_df.dropna(subset=[col for col in numeric_columns if col in result_df.columns])
        
        # Beräkna vinst/förlust i % för aktier med samma antal sålda aktier
        result_df['vinst_forlust_procent'] = np.nan
        
        # Gruppera efter antal sålda aktier
        for antal_salda in result_df['antal_salda'].unique():
            mask = result_df['antal_salda'] == antal_salda
            group_data = result_df[mask]
            
            if len(group_data) > 1:
                # Om vi har köp- och säljkurs, beräkna procent baserat på det
                if 'kopkurs' in result_df.columns and 'saljkurs' in result_df.columns:
                    kopkurs_mask = mask & result_df['kopkurs'].notna() & result_df['saljkurs'].notna()
                    result_df.loc[kopkurs_mask, 'vinst_forlust_procent'] = (
                        (result_df.loc[kopkurs_mask, 'saljkurs'] - result_df.loc[kopkurs_mask, 'kopkurs']) / 
                        result_df.loc[kopkurs_mask, 'kopkurs'] * 100
                    )
                
                # Om vi har vinst/förlust i kronor, beräkna procent baserat på det
                elif 'vinst_forlust' in result_df.columns and 'kopkurs' in result_df.columns:
                    vinst_mask = mask & result_df['vinst_forlust'].notna() & result_df['kopkurs'].notna()
                    result_df.loc[vinst_mask, 'vinst_forlust_procent'] = (
                        result_df.loc[vinst_mask, 'vinst_forlust'] / 
                        (result_df.loc[vinst_mask, 'kopkurs'] * result_df.loc[vinst_mask, 'antal_salda']) * 100
                    )
        
        cleaned_rows = len(result_df)
        print(f"Rader före rensning: {initial_rows}")
        print(f"Rader efter rensning: {cleaned_rows}")
        print(f"Hoppade över {initial_rows - cleaned_rows} felaktiga rader")
        
        return result_df
        
    except Exception as e:
        print(f"Fel vid läsning av CSV-fil: {e}")
        return None

def format_for_spreadsheet(df: pd.DataFrame) -> str:
    """
    Formaterar DataFrame för att kunna klistras in i kalkylark.
    
    Args:
        df: DataFrame att formatera
    
    Returns:
        Formaterad sträng för kalkylark
    """
    # Runda numeriska värden
    numeric_columns = df.select_dtypes(include=[np.number]).columns
    for col in numeric_columns:
        if 'procent' in col.lower():
            df[col] = df[col].round(2)
        else:
            df[col] = df[col].round(4)
    
    # Konvertera till sträng med tab-separering för kalkylark
    return df.to_csv(sep='\t', index=False, na_rep='')

def main():
    """Huvudfunktion för att köra analysen."""
    if len(sys.argv) < 2:
        print("Användning: python csv_stock_analyzer.py <csv_fil> [avgränsare]")
        print("Exempel: python csv_stock_analyzer.py aktier.csv")
        print("Exempel: python csv_stock_analyzer.py aktier.csv ';'")
        return
    
    file_path = sys.argv[1]
    delimiter = sys.argv[2] if len(sys.argv) > 2 else ','
    
    if not os.path.exists(file_path):
        print(f"Filen {file_path} finns inte!")
        return
    
    print(f"Laddar CSV-fil: {file_path}")
    print(f"Avgränsare: '{delimiter}'")
    print("-" * 50)
    
    # Ladda och analysera data
    df = load_and_analyze_csv(file_path, delimiter)
    
    if df is None:
        print("Kunde inte ladda eller analysera filen.")
        return
    
    # Visa resultat
    print("\nAnalysresultat:")
    print("=" * 50)
    print(df.to_string(index=False))
    
    # Formatera för kalkylark
    spreadsheet_format = format_for_spreadsheet(df.copy())
    
    # Spara till fil
    output_file = file_path.replace('.csv', '_analyzed.csv')
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(spreadsheet_format)
    
    print(f"\nResultat sparat till: {output_file}")
    print("\nFör att klistra in i kalkylark, kopiera texten nedan:")
    print("=" * 50)
    print(spreadsheet_format)

if __name__ == "__main__":
    main()
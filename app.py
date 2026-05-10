import streamlit as st
import pandas as pd

st.set_page_config(page_title="FM Markets Calculator", layout="wide")
st.title("📊 FM Markets: Return to Source Calculator")

st.markdown("""
Upload your transaction CSV. The system will filter for **Success** status 
and calculate the remaining balance per method group.
""")

def process_data(df):
    # Success logic
    df = df[(df['Success'] == True) & (df['Payment state'] == 'Success')]

    # Unified Mapping
    mapping = {
        'jena_pay': 'Card (generape)',
        'brightcart': 'Card (bright card)',
        'pay_maxis': 'Card (paymaxis)',
        'Credit Card': 'Card (General)',
        'volet': 'Wallet (volet)',
        'Volet': 'Wallet (volet)',
        'confirmo': 'Crypto (conform)',
        'Crypto': 'Crypto (conform)',
        'apple_pay_via_pay_maxis': 'Apple Pay',
        'Apple Pay': 'Apple Pay',
        'google_pay_via_pay_maxis': 'Google Pay',
        'd24': 'Form d24'
    }

    def standardize(row):
        source = row['Acquirer'] if row['Type'] == 'Deposit' else row['Method']
        return mapping.get(source, str(source))

    df['Standard Method'] = df.apply(standardize, axis=1)

    pivot = df.pivot_table(
        index=['User', 'Standard Method'],
        columns='Type',
        values='Value',
        aggfunc='sum',
        fill_value=0
    ).reset_index()

    if 'Deposit' not in pivot.columns: pivot['Deposit'] = 0
    if 'Withdraw' not in pivot.columns: pivot['Withdraw'] = 0

    pivot['Remaining Balance'] = pivot['Deposit'] - pivot['Withdraw']
    return pivot.rename(columns={'Deposit': 'Total Deposited', 'Withdraw': 'Total Withdrawn'})

uploaded_file = st.file_uploader("Upload Transaction CSV", type="csv")

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    result = process_data(df)
    
    st.subheader("Calculation Results")
    st.dataframe(result, use_container_width=True)
    
    csv = result.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Download Result CSV", data=csv, file_name="FM_Markets_Report.csv")

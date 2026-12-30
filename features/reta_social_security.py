from features.multi_language import translate_ui
import streamlit as st
import pandas as pd

def run_reta_social_security():
    st.subheader(translate_ui('RETA Social Security Calculator & Rental Retentions'))
    st.markdown(translate_ui('Compute tiered RETA social security contributions for Spanish autónomos based on net monthly/annual earnings and calculate quarterly rental retention deductions (Modelo 115/180) for office or commercial premises.'))
    
    tab1, tab2 = st.tabs([translate_ui('RETA Social Security Tiers'), translate_ui('Rental Retentions (Modelo 115)')])
    
    with tab1:
        st.markdown(translate_ui('### Tiered RETA Contribution Calculator (Sistema de Cotización por Ingresos Reales)'))
        net_monthly_earnings = st.number_input(translate_ui('Estimated Net Monthly Earnings (Rendimiento Neto Mensual) (€)'), min_value=0.0, value=1800.0, step=50.0, format='%.2f', key='reta_net_monthly_earnings')
        tarifa_plana = st.checkbox(translate_ui('New Autónomo — Tarifa Plana (€80/month first 12 months)'), value=False, key='reta_tarifa_plana_chk')
        
        # Determine 2026 RETA real-income tiered contribution brackets
        reta_tiers = [
            (670.0, 245.0, 275.0, "Tramo 1 (2026): < €670"),
            (900.0, 265.0, 305.0, "Tramo 2 (2026): €670 - €900"),
            (1166.0, 285.0, 325.0, "Tramo 3 (2026): €900 - €1,166"),
            (1300.0, 305.0, 350.0, "Tramo 4 (2026): €1,166 - €1,300"),
            (1500.0, 320.0, 365.0, "Tramo 5 (2026): €1,300 - €1,500"),
            (1700.0, 335.0, 385.0, "Tramo 6 (2026): €1,500 - €1,700"),
            (1850.0, 350.0, 405.0, "Tramo 7 (2026): €1,700.01 - €1,850.00"),
            (2330.0, 365.0, 435.0, "Tramo 8 (2026): €1,850 - €2,330"),
            (2760.0, 385.0, 465.0, "Tramo 9 (2026): €2,330 - €2,760"),
            (3190.0, 410.0, 495.0, "Tramo 10 (2026): €2,760 - €3,190"),
            (3620.0, 435.0, 525.0, "Tramo 11 (2026): €3,190 - €3,620"),
            (4050.0, 465.0, 565.0, "Tramo 12 (2026): €3,620 - €4,050"),
            (6000.0, 505.0, 615.0, "Tramo 13 (2026): €4,050 - €6,000"),
            (float('inf'), 565.0, 715.0, "Tramo 14 (2026): > €6,000")
        ]
        
        selected_tier = reta_tiers[-1]
        for limit, min_cuota, max_cuota, desc in reta_tiers:
            if net_monthly_earnings <= limit:
                selected_tier = (limit, min_cuota, max_cuota, desc)
                break
                
        min_c = 80.0 if tarifa_plana else selected_tier[1]
        max_c = 80.0 if tarifa_plana else selected_tier[2]
        
        st.info(f"{translate_ui('Matched RETA Bracket:')} **{'Tarifa Plana (€80 Flat Rate)' if tarifa_plana else selected_tier[3]}**")
        col_r1, col_r2 = st.columns(2)
        with col_r1:
            st.metric(translate_ui('Estimated Monthly Cuota (Min Base)'), f"{min_c:,.2f} EUR")
        with col_r2:
            st.metric(translate_ui('Estimated Monthly Cuota (Max Base)'), f"{max_c:,.2f} EUR")
            
        st.markdown(translate_ui('### Summary Table of RETA Brackets'))
        df_brackets = pd.DataFrame([
            {"Bracket": t[3], "Min Cuota (€)": t[1], "Max Cuota (€)": t[2]}
            for t in reta_tiers
        ])
        st.dataframe(df_brackets, use_container_width=True)
        
    with tab2:
        st.markdown(translate_ui('### Rental Retentions Calculator (Modelo 115 / Retenciones por Alquiler)'))
        st.markdown(translate_ui('If you rent an office, local, or warehouse for your business activity, you must withhold 19% of the rental amount and pay it quarterly to AEAT via Modelo 115.'))
        
        monthly_rent = st.number_input(translate_ui('Monthly Rental Cost (Base Imponible) (€)'), min_value=0.0, value=850.0, step=50.0, format='%.2f', key='reta_monthly_rent_input')
        retention_rate = 0.19
        monthly_retention = monthly_rent * retention_rate
        quarterly_retention = monthly_retention * 3
        annual_retention = monthly_retention * 12
        
        col_rc1, col_rc2, col_rc3 = st.columns(3)
        with col_rc1:
            st.metric(translate_ui('Monthly Retention (19%)'), f"{monthly_retention:,.2f} EUR")
        with col_rc2:
            st.metric(translate_ui('Quarterly Retention (Modelo 115)'), f"{quarterly_retention:,.2f} EUR")
        with col_rc3:
            st.metric(translate_ui('Annual Total Retention'), f"{annual_retention:,.2f} EUR")
            
        if st.button(translate_ui('Generate Modelo 115 Summary Report'), key='generate_mod115_report_btn'):
            st.success(translate_ui('Modelo 115 calculation computed successfully for quarterly submission!'))
            st.json({
                "Modelo": "Modelo 115 - Retenciones de Alquileres",
                "Monthly Base Rent": f"€{monthly_rent:.2f}",
                "Retention Rate": "19%",
                "Quarterly Payable Amount": f"€{quarterly_retention:.2f}",
                "Status": "Ready for AEAT Export"
            })

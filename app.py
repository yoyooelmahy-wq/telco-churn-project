import plotly.express as px
import streamlit as st
from src.preprocessing import load_data

st.set_page_config(page_title="Telco Churn Dashboard", layout="wide")
data = st.cache_data(load_data)()

st.sidebar.title("Telco churn")
page = st.sidebar.radio("Page", ["Business overview", "Customer analysis", "Churn analysis",
                                 "Revenue insights", "Discoveries"])
df = data
for col, label in [("Contract", "Contract"), ("InternetService", "Internet service"),
                   ("gender", "Gender"), ("SeniorCitizen", "Senior citizen"),
                   ("tenure_group", "Tenure (months)")]:
    chosen = st.sidebar.multiselect(label, sorted(data[col].unique()), placeholder="All")
    if chosen:
        df = df[df[col].isin(chosen)]

st.title(page)
if df.empty:
    st.warning("No customers match these filters. Remove a filter to continue.")
    st.stop()


def show(fig, note=None):
    st.plotly_chart(fig)
    if note:
        st.caption(note)


def rate(cols, frame=df):
    out = frame.groupby(cols)["churn_flag"].agg(["mean", "count"]).reset_index()
    out["Churn rate (%)"] = (out["mean"] * 100).round(1)
    return out.rename(columns={"count": "Customers"}).drop(columns="mean")


def rate_bar(col, title, color=None):
    cols = [col, color] if color else [col]
    return px.bar(rate(cols), x=col, y="Churn rate (%)", color=color, barmode="group",
                  text="Churn rate (%)", hover_data=["Customers"], title=title)


if page == "Business overview":
    a, b, c, d = st.columns(4)
    a.metric("Customers", f"{len(df):,}")
    b.metric("Churned customers", f"{df.churn_flag.sum():,}")
    c.metric("Churn rate", f"{df.churn_flag.mean():.1%}")
    d.metric("Average monthly charge", f"${df.MonthlyCharges.mean():.2f}")
    left, right = st.columns(2)
    with left:
        show(px.histogram(df, x="Contract", title="Customers by contract type"))
    with right:
        show(px.pie(df, names="Churn", hole=0.5, title="Churn distribution"))

elif page == "Customer analysis":
    for col, title in zip(st.columns(3), ["gender", "SeniorCitizen", "Partner"]):
        with col:
            show(px.histogram(df, x=title, title=f"Customers by {title}"))
    show(px.histogram(df, x="tenure", nbins=24, title="Tenure distribution (months)"))
    service = st.selectbox("Service", ["PhoneService", "InternetService", "OnlineSecurity",
                                       "TechSupport", "StreamingTV", "StreamingMovies"])
    show(px.histogram(df, x=service, title=f"Customers by {service}"))
    show(px.treemap(rate(["Contract", "InternetService"]), path=["Contract", "InternetService"],
                    values="Customers", color="Churn rate (%)", color_continuous_scale="Reds",
                    title="Customer segments"), "Box size is customers; darker means more churn.")

elif page == "Churn analysis":
    show(rate_bar("tenure_group", "Churn by tenure and contract", "Contract"))
    left, right = st.columns(2)
    with left:
        show(rate_bar("InternetService", "Churn by internet service"))
    with right:
        show(rate_bar("PaymentMethod", "Churn by payment method"))
    service = st.selectbox("Additional service", ["OnlineSecurity", "OnlineBackup", "DeviceProtection",
                                                  "TechSupport", "StreamingTV", "StreamingMovies"])
    show(rate_bar(service, f"Churn by {service}"))
    segment = st.selectbox("Compare segments by", ["gender", "SeniorCitizen", "Partner",
                                                   "Dependents", "PaperlessBilling"])
    show(rate_bar(segment, f"Churn by {segment}"))

elif page == "Revenue insights":
    lost = df.loc[df.Churn == "Yes", "MonthlyCharges"].sum()
    a, b = st.columns(2)
    a.metric("Monthly charges of churned customers", f"${lost:,.0f}")
    b.metric("Share of all monthly charges", f"{lost / df.MonthlyCharges.sum():.1%}")
    show(px.box(df, x="Churn", y="MonthlyCharges", title="Monthly charges by churn status"))
    high = df[df.MonthlyCharges >= data.MonthlyCharges.quantile(0.75)]
    st.subheader("High-value customers (top 25% of monthly charges)")
    st.dataframe(rate(["Contract", "InternetService"], high), hide_index=True)
    st.subheader("Highest-churn groups (at least 50 customers)")
    groups = rate(["Contract", "InternetService", "tenure_group"])
    st.dataframe(groups[groups.Customers >= 50].nlargest(8, "Churn rate (%)"), hide_index=True)
    st.info("Retention opportunity: start with large, high-churn groups that pay high monthly charges.")

else:
    st.write("These charts follow the filters in the sidebar.")
    show(rate_bar("tenure_group", "1. How churn changes with tenure"),
         "Recommendation: test a first-year onboarding and support programme.")
    show(rate_bar("Contract", "2. How churn differs by contract"),
         "Recommendation: test an incentive for moving to a longer contract.")
    show(rate_bar("InternetService", "3. How churn differs by internet service"),
         "Recommendation: investigate fiber price and service quality.")
    show(rate_bar("TechSupport", "4. Churn with and without tech support"),
         "Recommendation: trial free tech support with a small group of new customers.")
    st.caption("These are relationships in the data. They do not prove why customers leave.")

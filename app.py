import streamlit as st
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Fuzzy Logic Controller",
    layout="wide"
)

# 1. MEMBERSHIP FUNCTION

# Temperature
T = {
    "Low": [(0, 1), (10, 1), (20, 0), (50, 0)],
    "Medium": [(0, 0), (15, 0), (25, 1), (35, 0), (50, 0)],
    "High": [(0, 0), (30, 0), (40, 1), (50, 1)]
}

# Humidity
H = {
    "Low": [(0, 1), (20, 1), (40, 0), (100, 0)],
    "Medium": [(0, 0), (30, 0), (50, 1), (70, 0), (100, 0)],
    "High": [(0, 0), (60, 0), (80, 1), (100, 1)]
}

# Fan Speed
FS = {
    "Slow": [(0, 1), (1, 1), (1.5, 0), (3, 0)],
    "Medium": [(0, 0), (1, 0), (1.5, 1), (2, 0), (3, 0)],
    "Fast": [(0, 0), (1.5, 0), (2, 1), (3, 1)]
}

# 2. PERSAMAAN GARIS LURUS

def membership(x, points):

    for i in range(len(points) - 1):

        x1, y1 = points[i]
        x2, y2 = points[i + 1]

        if x1 <= x <= x2:

            mu = y1 + (y2 - y1) * (x - x1) / (x2 - x1)

            return mu

    return 0

# 3. INPUT

st.title("Fuzzy Logic Controller")

st.caption("Air Conditioner Fan Speed | Mamdani Max-Min")
st.caption("Oleh: Rizki Ramadhan Ashari")

col1, col2 = st.columns(2)

with col1:
    temperature = st.slider(
        "Temperature (°C)",
        0.0, 50.0, 32.9, 0.1
    )

with col2:
    humidity = st.slider(
        "Humidity (%)",
        0, 100, 64
    )

# 4. FUZZIFICATION

mu_T = {}
mu_H = {}

for label in T:
    mu_T[label] = membership(temperature, T[label])

for label in H:
    mu_H[label] = membership(humidity, H[label])

# Fungsi menggambar grafik membership
def plot_membership(data, value, title, xlabel):

    fig, ax = plt.subplots(figsize=(6, 3))

    for label, points in data.items():

        x, y = zip(*points)

        ax.plot(x, y, label=label, linewidth=2)

        mu = membership(value, points)

        if mu > 0:
            ax.scatter(value, mu, color="black")

    ax.axvline(
        value,
        color="black",
        linestyle="--"
    )

    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Membership (μ)")
    ax.set_ylim(0, 1.1)
    ax.legend()
    ax.grid(alpha=0.2)

    fig.tight_layout()

    return fig

st.divider()
st.header("1. Fuzzification")

col1, col2 = st.columns(2)

with col1:

    st.subheader("Temperature")

    st.pyplot(
        plot_membership(
            T,
            temperature,
            "Temperature Membership",
            "Temperature (°C)"
        )
    )

    for label in mu_T:
        st.write(f"T_{label} = {mu_T[label]:.4f}")

with col2:

    st.subheader("Humidity")

    st.pyplot(
        plot_membership(
            H,
            humidity,
            "Humidity Membership",
            "Humidity (%)"
        )
    )

    for label in mu_H:
        st.write(f"H_{label} = {mu_H[label]:.4f}")

# 5. FUZZY RULE (MIN)

rules = [
    ["Slow",   "Slow",   "Medium"],
    ["Slow",   "Medium", "Fast"],
    ["Medium", "Fast",   "Fast"]
]

labels = ["Low", "Medium", "High"]

rule_results = []

for i in range(3):
    for j in range(3):

        t_label = labels[i]
        h_label = labels[j]

        output = rules[i][j]

        # Operator MIN
        w = min(mu_T[t_label], mu_H[h_label])

        rule_results.append({
            "Rule": f"R{i * 3 + j + 1}",
            "Temperature": t_label,
            "Humidity": h_label,
            "Output": output,
            "MIN": w
        })


st.divider()
st.header("2. Fuzzy Rule (MIN)")

st.latex(
    r"w_k = \min[\mu_{A_1^k}(x_1),"
    r"\mu_{A_2^k}(x_2)]"
)

# Tabel Fuzzy Rule 3 x 3
table = {"Temperature": labels}

for j in range(3):

    column = []

    for i in range(3):

        result = rule_results[i * 3 + j]

        output = result["Output"]
        w = result["MIN"]

        column.append(f"{output} ({w:.2f})")

    table[f"H_{labels[j]}"] = column

st.table(table)

# 6. AGGREGATION (MAX)

w_max = {
    "Slow": 0,
    "Medium": 0,
    "Fast": 0
}

hasil_min = {
    "Slow": [],
    "Medium": [],
    "Fast": []
}

for result in rule_results:

    output = result["Output"]
    w = result["MIN"]

    hasil_min[output].append(w)

    w_max[output] = max(w_max[output], w)

st.divider()
st.header("3. Fuzzy Rule Aggregation (MAX)")

st.latex(r"w_{MAX} = \max(w_k)")

table_max = []

for label in w_max:

    table_max.append({
        "Fan Speed": label,
        "Hasil MIN": " ; ".join(
            f"{w:.4f}" for w in hasil_min[label]
        ),
        "Hasil MAX": f"{w_max[label]:.4f}"
    })

st.table(table_max)

# 7. MAMDANI IMPLICATION DAN AGGREGATION

# Domain Fan Speed: 0 - 3
# Interval: 0.001
dz = 0.001

z = [i * dz for i in range(3001)]

mu_slow = []
mu_medium = []
mu_fast = []
mu_C = []

for zi in z:

    # Implication MIN
    slow = min(
        w_max["Slow"],
        membership(zi, FS["Slow"])
    )

    medium = min(
        w_max["Medium"],
        membership(zi, FS["Medium"])
    )

    fast = min(
        w_max["Fast"],
        membership(zi, FS["Fast"])
    )

    mu_slow.append(slow)
    mu_medium.append(medium)
    mu_fast.append(fast)

    # Aggregation MAX
    mu_C.append(max(slow, medium, fast))

# 8. DEFUZZIFICATION CENTROID

# Integral numerik metode trapezoidal
A = 0
M = 0

for i in range(len(z) - 1):

    # Luas
    A += (mu_C[i] + mu_C[i + 1]) * dz / 2

    # Momen
    M += (
        z[i] * mu_C[i] +
        z[i + 1] * mu_C[i + 1]
    ) * dz / 2


if A != 0:
    z_star = M / A
else:
    z_star = 0

# Menentukan kategori output
category = max(
    FS,
    key=lambda label: membership(z_star, FS[label])
)

# 9. GRAFIK OUTPUT

st.divider()
st.header("4. Defuzzification (Centroid)")

fig, ax = plt.subplots(figsize=(10, 4))

colors = {
    "Slow": "tab:blue",
    "Medium": "tab:orange",
    "Fast": "tab:green"
}

# Membership function awal
for label, points in FS.items():

    x, y = zip(*points)

    ax.plot(
        x, y,
        linestyle="--",
        color=colors[label],
        label=label
    )

# Hasil pemotongan MIN
ax.plot(z, mu_slow, color="tab:blue")
ax.plot(z, mu_medium, color="tab:orange")
ax.plot(z, mu_fast, color="tab:green")

# Hasil agregasi MAX
ax.fill_between(
    z, mu_C,
    color="gray",
    alpha=0.3
)

ax.plot(
    z, mu_C,
    color="black",
    linewidth=2,
    label="Aggregation MAX"
)

# Garis centroid
ax.axvline(
    z_star,
    color="red",
    linestyle="--",
    linewidth=2,
    label=f"Centroid = {z_star:.4f}"
)

ax.set_title("Fan Speed Membership Function")
ax.set_xlabel("Fan Speed (z)")
ax.set_ylabel("Membership (μ)")
ax.set_xlim(0, 3)
ax.set_ylim(0, 1.1)
ax.legend()
ax.grid(alpha=0.2)

fig.tight_layout()

st.pyplot(fig)

# 10. HASIL AKHIR

st.subheader("Defuzzification Result")

col1, col2 = st.columns([1.2, 1], gap="medium")

# PANEL KIRI: PERHITUNGAN CENTROID
with col1:
    with st.container(border=True):

        st.markdown("#### Centroid Calculation")

        st.latex(
            r"z^* = "
            r"\frac{\int_0^3 \mu_C(z)\cdot z\,dz}"
            r"{\int_0^3 \mu_C(z)\,dz}"
        )

        st.divider()

        st.markdown(f"**Luas Total (A):** {A:.6f}")
        st.markdown(f"**Momen Total (M):** {M:.8f}")

        st.divider()

        st.latex(
            rf"z^* = \frac{{{M:.8f}}}{{{A:.6f}}}"
        )

        st.latex(
            rf"\boxed{{z^* = {z_star:.4f}}}"
        )
        
# PANEL KANAN: HASIL AKHIR
with col2:
    with st.container(border=True):

        st.markdown("#### Final Result")

        st.metric(
            label="Fan Speed (z*)",
            value=f"{z_star:.4f}"
        )

        st.progress(
            max(0.0, min(z_star / 3, 1.0))
        )

        left, right = st.columns(2)

        left.caption("0 — Minimum")
        right.caption("3 — Maximum")

        st.divider()

        st.metric(
            label="Fan Speed Category",
            value=category
        )

        if category == "Slow":
            st.caption("Kecepatan kipas rendah")

        elif category == "Medium":
            st.caption("Kecepatan kipas sedang")

        else:
            st.caption("Kecepatan kipas tinggi")
from dash import Dash, html, dcc, Input, Output
import plotly.express as px
import pandas as pd

# ====== 1) 读取数据 ======
CSV_PATH = "cap_data+blue04+z.csv"  # 确保与 app.py 在同一文件夹
df = pd.read_csv(CSV_PATH, encoding="utf-8-sig")

# 统一把可转成数字的列转为数值（无效的转为 NaN，避免字符串影响作图）
for col in df.columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

TIME_COL = "Time_s"  # 你的时间列名
if TIME_COL not in df.columns:
    raise ValueError(f"找不到时间列 {TIME_COL}，请检查 CSV 表头。")

# 纵轴可选的数值列（排除时间列）
y_candidates = [c for c in df.columns if c != TIME_COL and pd.api.types.is_numeric_dtype(df[c])]
if not y_candidates:
    raise ValueError("没有可用的数值列（除 Time_s 外）。请检查 CSV。")

default_y = y_candidates[0]

# ====== 2) 创建应用与布局 ======
app = Dash(__name__)
app.layout = html.Div(
    [
        html.H2("Sensor Data Dashboard", style={"textAlign": "center"}),

        html.Div(
            [
                html.Label("选择要显示的信号："),
                dcc.Dropdown(
                    id="y-col",
                    options=[{"label": col, "value": col} for col in y_candidates],
                    value=default_y,
                    clearable=False,
                    style={"width": "320px"},
                ),
            ],
            style={"marginBottom": "10px"},
        ),

        dcc.Graph(id="line-plot", style={"height": "70vh"}),
    ],
    style={"maxWidth": "1100px", "margin": "0 auto", "padding": "12px"},
)

# ====== 3) 交互回调：切换纵轴信号 ======
@app.callback(Output("line-plot", "figure"), Input("y-col", "value"))
def update_plot(y_col):
    fig = px.line(
        df,
        x=TIME_COL,
        y=y_col,
        title=f"{y_col} vs {TIME_COL}",
        labels={TIME_COL: TIME_COL, y_col: y_col},
    )
    fig.update_layout(hovermode="x unified")
    return fig

# ====== 4) 启动 ======
if __name__ == "__main__":
    app.run(debug=True)   # 注意：新版本用 app.run，而不是 app.run_server

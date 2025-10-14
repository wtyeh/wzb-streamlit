import streamlit as st
import streamlit.components.v1 as components


class TestPage:
    """系统设置页面类"""

    def __init__(self):
        pass

    def render(self):
        """渲染页面"""

        st.title("民兵组织结构网络图")

        # OrgChart 数据结构
        org_data = {
            "id": "root",
            "name": "潼射镇人民武装部",
            "children": [
                {
                    "id": "normal",
                    "name": "普通民兵",
                    "children": [
                        {"id": "mhsc", "name": "马黄寺中心村民兵连马黄寺中心村民兵连"},
                        {"id": "mlc", "name": "弥勒村中心村民兵连"},
                        {"id": "yhb", "name": "玉皇堡村民兵连"},
                        {"id": "xf", "name": "幸福中心村民兵连"},
                        {"id": "jm", "name": "金马中心村民兵连"},
                        {"id": "xf2", "name": "幸福中心村民兵连"},
                        {"id": "hm", "name": "鹤鸣中心村民兵连"},
                        {"id": "md", "name": "马墩村民兵连"},
                        {"id": "bqg", "name": "板桥沟民兵连"},
                    ],
                },
                {
                    "id": "key",
                    "name": "基干民兵",
                    "children": [
                        {"id": "ftw", "name": "反恐维稳班"},
                        {"id": "fxkh", "name": "防汛抗洪班"},
                        {"id": "slcy", "name": "森林草原灭火班"},
                        {"id": "zhqw", "name": "综合勤务班"},
                    ],
                },
            ],
        }

        def mark_leaf_nodes(node: dict) -> None:
            """递归为叶子节点添加专用 CSS 类"""

            children = node.get("children", []) or []
            if not children:
                existing_class = node.get("className", "").strip()
                node["className"] = (existing_class + " leaf-node").strip()
                return

            for child in children:
                mark_leaf_nodes(child)

        mark_leaf_nodes(org_data)

        # OrgChart 渲染 HTML
        import json

        orgchart_html = f"""
    <link rel='stylesheet' href='https://cdnjs.cloudflare.com/ajax/libs/orgchart/2.1.9/css/jquery.orgchart.min.css'>
        <div id='orgchart-container'></div>
        <style>
            #orgchart-container {{
                width: 100%;
                min-height: 500px;
            }}
            .orgchart .node.leaf-node {{
                width: 50px;
                min-height: 150px;
                padding: 12px 6px;
                display: flex;
                align-items: center;
                justify-content: center;
            }}
            .orgchart .node.leaf-node .title {{
                writing-mode: vertical-rl;
                text-orientation: upright;
                letter-spacing: 0.1em;
                white-space: nowrap;
                display: inline-flex;
                align-items: center;
                justify-content: center;
                min-height: 150px;
                height: auto;
            }}
        </style>
    <script src='https://cdnjs.cloudflare.com/ajax/libs/jquery/3.6.0/jquery.min.js'></script>
    <script src='https://cdnjs.cloudflare.com/ajax/libs/orgchart/2.1.9/js/jquery.orgchart.min.js'></script>
        <script>
        const orgData = {json.dumps(org_data, ensure_ascii=False)};
        function renderOrgChart() {{
            if (window.jQuery && window.jQuery.fn && window.jQuery.fn.orgchart && window.jQuery('#orgchart-container').length) {{
                window.jQuery('#orgchart-container').orgchart({{
                    'data': orgData,
                    'pan': true,
                    'zoom': true,
                }});
            }} else {{
                setTimeout(renderOrgChart, 100);
            }}
        }}
        renderOrgChart();
        </script>
        """

        components.html(orgchart_html, height=600, scrolling=True)

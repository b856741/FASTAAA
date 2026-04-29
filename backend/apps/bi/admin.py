from fastapi import Request
from fastapi_amis_admin.admin import admin
from fastapi_amis_admin.admin.admin import PageSchema
from fastapi_amis_admin.amis.components import Page, Html


class BIAdmin(admin.PageAdmin):
    page_schema = PageSchema(label="商業智能 BI", icon="fa fa-chart-line")

    async def get_page(self, request: Request) -> Page:
        return Page(
            title="Embedded BI Dashboard",
            body=[
                Html(html="""
                    <div style='padding:24px'>
                        <h2>歡迎來到 Gemio BI</h2>
                        <p>嵌入式 Power BI 與自定義報表中心（即將推出）</p>
                        <div style='display:flex;gap:16px;margin-top:24px'>
                            <div style='flex:1;padding:16px;border:1px solid #eee;border-radius:8px;text-align:center'>
                                <i class='fa fa-shopping-cart fa-2x' style='margin-bottom:8px'></i>
                                <div>銷售分析</div>
                            </div>
                            <div style='flex:1;padding:16px;border:1px solid #eee;border-radius:8px;text-align:center'>
                                <i class='fa fa-truck fa-2x' style='margin-bottom:8px'></i>
                                <div>供應鏈追蹤</div>
                            </div>
                            <div style='flex:1;padding:16px;border:1px solid #eee;border-radius:8px;text-align:center'>
                                <i class='fa fa-users fa-2x' style='margin-bottom:8px'></i>
                                <div>人力資源報表</div>
                            </div>
                        </div>
                    </div>
                """)
            ]
        )

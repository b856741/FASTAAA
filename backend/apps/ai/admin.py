from fastapi import Request
from fastapi_amis_admin.admin import admin
from fastapi_amis_admin.admin.admin import PageSchema
from fastapi_amis_admin.amis.components import Page, Html


class AIAdmin(admin.PageAdmin):
    page_schema = PageSchema(label="人工智慧 AI", icon="fa fa-robot")

    async def get_page(self, request: Request) -> Page:
        return Page(
            title="CoreLink AI Engine",
            body=[
                Html(html="""
                    <div style='padding:48px;text-align:center'>
                        <i class='fa fa-robot fa-4x' style='margin-bottom:16px;color:#888'></i>
                        <h2>AI 模組準備中</h2>
                        <p>智能預測、異常偵測與自動化工作流模組即將推出</p>
                    </div>
                """)
            ]
        )

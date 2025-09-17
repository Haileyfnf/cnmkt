import anthropic
from settings import Config
from utils import SQLUtil
import polars as pl


class SalesAnalysisLLM:
    CURRENT_MODULE_PATH = Config.ROOT_DIR + '/src/ai/sales/weekly/'  # 현재 모듈위치
    OUTPUT_PATH_LLM_MD = CURRENT_MODULE_PATH + '/output_llm_md/'  # 산출물 저장경로 (LLM)

    @staticmethod
    def send_message_claude(prompt):
        client = anthropic.Anthropic(
            api_key=Config.CLAUDE_API_KEY
        )
        try:
            message = client.messages.create(
                model=Config.CLAUDE_MODEL_VERSION,
                max_tokens=4000,
                temperature=0.7,
                messages=[{"role": "user", "content": prompt}])

            # 잘림 여부 확인
            if message.stop_reason == "max_tokens":
                print("응답이 잘렸습니다!")

            return message.content[0].text

        except Exception as e:
            return f"오류 발생: {e}"

    @staticmethod
    def save_to_markdown(content, filename):
        """텍스트를 마크다운 파일로 저장"""
        try:
            with open(f"{filename}.md", "w", encoding="utf-8") as f:
                f.write(content)
            print(f"파일 저장 완료: {filename}.md")
        except Exception as e:
            print(f"저장 실패: {e}")

    @staticmethod
    def get_markdown_file_content(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            markdown_content = f.read()
        return markdown_content

    # 브랜드 전체
    class Brand:
        def __init__(self):
            self.engine = SQLUtil.get_snowflake_engine()

        def __del__(self):
            self.engine.dispose()

        def brd_sales(self):
            sql = """
                  WITH PRDT AS (SELECT PRDT_CD
                                     , PARENT_PRDT_KIND_NM
                                     , PRDT_KIND_NM
                                     , ITEM
                                     , SESN
                                     , SESN_SUB_NM
                                     , ADULT_KIDS_NM
                                     , ITEM_NM
                                     , SEX_NM
                                     , CASE
                                           WHEN ITEM IN ('TR', 'TP', 'TB') THEN '트레이닝'::TEXT
                                           WHEN ITEM IN ('SK', 'OP', 'LG') THEN '팬츠'::TEXT
                                           WHEN ITEM IN ('PT', 'SP') THEN '팬츠'::TEXT
                                           WHEN ITEM IN ('MT', 'HD') THEN '맨투맨'::TEXT
                                           WHEN ITEM IN ('RS', 'RL', 'TL', 'ZT', 'TS', 'WS', 'KT', 'RT') THEN '티셔츠'::TEXT
                                           WHEN ITEM IN ('DJ', 'DV', 'VT') THEN '다운'::TEXT
                                           WHEN ITEM IN ('WJ', 'SS', 'JP', 'PD') THEN '아우터'::TEXT
                                           WHEN ITEM IN ('BR', 'SL', 'SW', 'SZ', 'SB') THEN '스윔'::TEXT
                                           WHEN ITEM IN ('AZ') THEN '세트'::TEXT
                                           WHEN PARENT_PRDT_KIND_NM != '의류' AND PRDT_KIND_NM = 'Shoes' then '슈즈'::TEXT
                                           WHEN PARENT_PRDT_KIND_NM != '의류' AND PRDT_KIND_NM != 'Shoes' then '용품'::TEXT
                                           ELSE 'TBA'::TEXT END AS ITEM_GROUP
                                FROM PRCS.DB_PRDT
                                WHERE BRD_CD = 'X')
                     , GROUP_DATA AS (SELECT END_DT
                                           , PARENT_PRDT_KIND_NM
                                           , PRDT_KIND_NM
                                           , ITEM
                                           , SESN
                                           , SESN_SUB_NM
                                           , ADULT_KIDS_NM
                                           , SEX_NM
                                           , ITEM_NM
                                           , ITEM_GROUP
                                           , SUM(SALES_CY) AS SALES_CY
                                           , SUM(SALES_PY) AS SALES_PY
                                           , SUM(QTY_CY)   AS QTY_CY
                                           , SUM(QTY_PY)   AS QTY_PY
                                           , SUM(TAG_CY)   AS TAG_CY
                                           , SUM(TAG_PY)   AS TAG_PY
                                      FROM (SELECT END_DT
                                                 , PARENT_PRDT_KIND_NM
                                                 , PRDT_KIND_NM
                                                 , ITEM
                                                 , A.SESN
                                                 , SESN_SUB_NM
                                                 , ADULT_KIDS_NM
                                                 , SEX_NM
                                                 , ITEM_NM
                                                 , ITEM_GROUP
                                                 , SALE_NML_SALE_AMT_CNS + SALE_RET_SALE_AMT_CNS AS SALES_CY
                                                 , 0                                             AS SALES_PY
                                                 , SALE_NML_QTY_CNS + SALE_RET_QTY_CNS           AS QTY_CY
                                                 , 0                                             AS QTY_PY
                                                 , SALE_NML_TAG_AMT_CNS + SALE_RET_TAG_AMT_CNS   AS TAG_CY
                                                 , 0                                             AS TAG_PY
                                            FROM PRDT A,
                                                 PRCS.DB_SCS_W B
                                            WHERE A.PRDT_CD = B.PRDT_CD
                                              AND END_DT = '2025-08-03'::DATE
                                            UNION ALL
                                            SELECT END_DT::DATE + 364
                                                 , PARENT_PRDT_KIND_NM
                                                 , PRDT_KIND_NM
                                                 , ITEM
                                                 , A.SESN
                                                 , SESN_SUB_NM
                                                 , ADULT_KIDS_NM
                                                 , SEX_NM
                                                 , ITEM_NM
                                                 , ITEM_GROUP
                                                 , 0                                             AS SALES_CY
                                                 , SALE_NML_SALE_AMT_CNS + SALE_RET_SALE_AMT_CNS AS SALES_PY
                                                 , 0                                             AS QTY_CY
                                                 , SALE_NML_QTY_CNS + SALE_RET_QTY_CNS           AS QTY_PY
                                                 , 0                                             AS TAG_CY
                                                 , SALE_NML_TAG_AMT_CNS + SALE_RET_TAG_AMT_CNS   AS TAG_PY
                                            FROM PRDT A,
                                                 PRCS.DB_SCS_W B
                                            WHERE A.PRDT_CD = B.PRDT_CD
                                              AND END_DT = '2025-08-03'::DATE - 364)

                                      GROUP BY END_DT
                                             , PARENT_PRDT_KIND_NM
                                             , PRDT_KIND_NM
                                             , ITEM
                                             , SESN
                                             , SESN_SUB_NM
                                             , ADULT_KIDS_NM
                                             , SEX_NM
                                             , ITEM_NM
                                             , ITEM_GROUP
                                      HAVING SUM(SALES_CY) != 0
                                          OR SUM(SALES_PY) != 0
                                          OR SUM(QTY_CY) != 0
                                          OR SUM(QTY_PY) != 0
                                          OR SUM(TAG_CY) != 0
                                          OR SUM(TAG_PY) != 0
                                      ORDER BY END_DT)
                  SELECT ADULT_KIDS_NM
                       , SALES_CY
                       , SALES_PY
                       , CASE
                             WHEN SALES_PY != 0 THEN ROUND(SALES_CY / SALES_PY * 100) || '%'
                             ELSE NULL END AS GROWTH
                  FROM (SELECT ADULT_KIDS_NM, SUM(SALES_CY) AS SALES_CY, SUM(SALES_PY) AS SALES_PY
                        FROM GROUP_DATA
                        GROUP BY ADULT_KIDS_NM
                        UNION ALL
                        SELECT '전체', SUM(SALES_CY) AS SALES_CY, SUM(SALES_PY) AS SALES_PY
                        FROM GROUP_DATA) \
                  """
            df = pl.read_database(sql, self.engine)
            records = df.to_dicts()

            prompt = f"""
            너는 비즈니스 분석가야.
            밑에 전달하는 데이터를 바탕으로 매출 분석해줘. 가이드라인 잘 따라줘. response text는 Markdown형태로 작성해줘. 

            ADULT_KIDS_NM은 브랜드전체, 성인, 키즈를 의미해
            SALES_CY_는 당해 매출을 의미해
            SALES_PY_는 전년 매출을 의미해
            GROWTH는 전년실적 대비율을 의미해

            <가이드라인>
            1. 사업부매출 전체는 얼마입니다. 전년비 신장율은 얼마입니다형태로 표현해줘
            2. 성인/키즈에 대한 매출비중은 얼마입니다. 전년비 신장율은 얼마입니다.
            3. 추가적인 액션은 추천하지 않아도 돼.
            5. 한줄에 문장은 최대 100자까지만 쓰고, 줄바꿈 해줘
            6. 최대 줄은 30줄까지야. 그 이상은 쓰지마
            7. 브랜드 전체분석하고 빈줄 삽입, 성인분석 후 빈줄 삽입, 키즈분석 후 빈줄 삽입해줘
            8. 매출 숫자는 절대로 변형하면 안돼. 

            <데이터>
            {records}
            """

            # LLM호출후 저장
            response = SalesAnalysisLLM.send_message_claude(prompt)
            file_name = '사업부매출분석'
            file_path = SalesAnalysisLLM.OUTPUT_PATH_LLM_MD + file_name
            SalesAnalysisLLM.save_to_markdown(response, file_path)

            return pl

        def brd_adult_kids_category_sales(self):
            sql = """
                  WITH PRDT AS (SELECT PRDT_CD
                                     , PARENT_PRDT_KIND_NM
                                     , PRDT_KIND_NM
                                     , ITEM
                                     , SESN
                                     , SESN_SUB_NM
                                     , ADULT_KIDS_NM
                                     , ITEM_NM
                                     , SEX_NM
                                     , CASE
                                           WHEN ITEM IN ('TR', 'TP', 'TB') THEN '트레이닝'::TEXT
                                           WHEN ITEM IN ('SK', 'OP', 'LG') THEN '팬츠'::TEXT
                                           WHEN ITEM IN ('PT', 'SP') THEN '팬츠'::TEXT
                                           WHEN ITEM IN ('MT', 'HD') THEN '맨투맨'::TEXT
                                           WHEN ITEM IN ('RS', 'RL', 'TL', 'ZT', 'TS', 'WS', 'KT', 'RT') THEN '티셔츠'::TEXT
                                           WHEN ITEM IN ('DJ', 'DV', 'VT') THEN '다운'::TEXT
                                           WHEN ITEM IN ('WJ', 'SS', 'JP', 'PD') THEN '아우터'::TEXT
                                           WHEN ITEM IN ('BR', 'SL', 'SW', 'SZ', 'SB') THEN '스윔'::TEXT
                                           WHEN ITEM IN ('AZ') THEN '세트'::TEXT
                                           WHEN PARENT_PRDT_KIND_NM != '의류' AND PRDT_KIND_NM = 'Shoes' then '슈즈'::TEXT
                                           WHEN PARENT_PRDT_KIND_NM != '의류' AND PRDT_KIND_NM != 'Shoes' then '용품'::TEXT
                                           ELSE 'TBA'::TEXT END AS ITEM_GROUP
                                FROM PRCS.DB_PRDT
                                WHERE BRD_CD = 'X')
                     , GROUP_DATA AS (SELECT END_DT
                                           , PARENT_PRDT_KIND_NM
                                           , PRDT_KIND_NM
                                           , ITEM
                                           , SESN
                                           , SESN_SUB_NM
                                           , ADULT_KIDS_NM
                                           , SEX_NM
                                           , ITEM_NM
                                           , ITEM_GROUP
                                           , SUM(SALES_CY) AS SALES_CY
                                           , SUM(SALES_PY) AS SALES_PY
                                           , SUM(QTY_CY)   AS QTY_CY
                                           , SUM(QTY_PY)   AS QTY_PY
                                           , SUM(TAG_CY)   AS TAG_CY
                                           , SUM(TAG_PY)   AS TAG_PY
                                      FROM (SELECT END_DT
                                                 , PARENT_PRDT_KIND_NM
                                                 , PRDT_KIND_NM
                                                 , ITEM
                                                 , A.SESN
                                                 , SESN_SUB_NM
                                                 , ADULT_KIDS_NM
                                                 , SEX_NM
                                                 , ITEM_NM
                                                 , ITEM_GROUP
                                                 , SALE_NML_SALE_AMT_CNS + SALE_RET_SALE_AMT_CNS AS SALES_CY
                                                 , 0                                             AS SALES_PY
                                                 , SALE_NML_QTY_CNS + SALE_RET_QTY_CNS           AS QTY_CY
                                                 , 0                                             AS QTY_PY
                                                 , SALE_NML_TAG_AMT_CNS + SALE_RET_TAG_AMT_CNS   AS TAG_CY
                                                 , 0                                             AS TAG_PY
                                            FROM PRDT A,
                                                 PRCS.DB_SCS_W B
                                            WHERE A.PRDT_CD = B.PRDT_CD
                                              AND END_DT = '2025-08-03'::DATE
                                            UNION ALL
                                            SELECT END_DT::DATE + 364
                                                 , PARENT_PRDT_KIND_NM
                                                 , PRDT_KIND_NM
                                                 , ITEM
                                                 , A.SESN
                                                 , SESN_SUB_NM
                                                 , ADULT_KIDS_NM
                                                 , SEX_NM
                                                 , ITEM_NM
                                                 , ITEM_GROUP
                                                 , 0                                             AS SALES_CY
                                                 , SALE_NML_SALE_AMT_CNS + SALE_RET_SALE_AMT_CNS AS SALES_PY
                                                 , 0                                             AS QTY_CY
                                                 , SALE_NML_QTY_CNS + SALE_RET_QTY_CNS           AS QTY_PY
                                                 , 0                                             AS TAG_CY
                                                 , SALE_NML_TAG_AMT_CNS + SALE_RET_TAG_AMT_CNS   AS TAG_PY
                                            FROM PRDT A,
                                                 PRCS.DB_SCS_W B
                                            WHERE A.PRDT_CD = B.PRDT_CD
                                              AND END_DT = '2025-08-03'::DATE - 364)

                                      GROUP BY END_DT
                                             , PARENT_PRDT_KIND_NM
                                             , PRDT_KIND_NM
                                             , ITEM
                                             , SESN
                                             , SESN_SUB_NM
                                             , ADULT_KIDS_NM
                                             , SEX_NM
                                             , ITEM_NM
                                             , ITEM_GROUP
                                      HAVING SUM(SALES_CY) != 0
                                          OR SUM(SALES_PY) != 0
                                          OR SUM(QTY_CY) != 0
                                          OR SUM(QTY_PY) != 0
                                          OR SUM(TAG_CY) != 0
                                          OR SUM(TAG_PY) != 0
                                      ORDER BY END_DT)
                  SELECT ADULT_KIDS_NM
                       , ITEM_GROUP
                       , SALES_CY
                       , SALES_PY
                       , CASE
                             WHEN SALES_PY != 0 THEN ROUND(SALES_CY / SALES_PY * 100) || '%'
                             ELSE NULL END   AS GROWTH
                       , SALES_CY - SALES_PY AS GAP
                  FROM (SELECT ADULT_KIDS_NM, ITEM_GROUP, SUM(SALES_CY) AS SALES_CY, SUM(SALES_PY) AS SALES_PY
                        FROM GROUP_DATA
                        GROUP BY ADULT_KIDS_NM, ITEM_GROUP)
                  ORDER BY ADULT_KIDS_NM, SALES_CY DESC \
 \
                  """

            df = pl.read_database(sql, self.engine)
            records = df.to_dicts()

            prompt = f"""
            너는 비즈니스 분석가야.
            밑에 전달하는 데이터를 바탕으로 매출 분석해줘. 가이드라인 잘 따라줘. response text는 Markdown형태로 작성해줘. 

            ADULT_KIDS_NM은 성인, 키즈를 의미해
            ITEM_GROUP은 카테고리를 의미해
            SALES_CY_는 당해 매출을 의미해
            SALES_PY_는 전년 매출을 의미해
            GROWTH는 전년실적 대비율을 의미해
            GAP은 전년비 매출차이를 의미해

            <가이드라인>
            1. 성인,키즈별로 전년비 대비율이 높은 카테고리를 명시해줘
            1. 성인,키즈별로 전년비 대비율이 높은 카테고리를 명시해줘
            1. 성인,키즈별로 전년비 매출갭이 높은 카테고리를 명시해줘
            2. 성인/키즈별 각 카테고리 매출비중을 명시해줘
            3. 추가적인 액션은 추천하지 않아도 돼.
            5. 한줄에 문장은 최대 100자까지만 쓰고, 줄바꿈 해줘
            6. 최대 줄은 30줄까지야. 그 이상은 쓰지마
            7. 성인분석 후 빈줄 삽입, 키즈분석 후 빈줄 삽입해줘
            8. 매출 숫자는 절대로 변형하면 안돼. 

            <데이터>
            {records}
            """

            # LLM호출후 저장
            response = SalesAnalysisLLM.send_message_claude(prompt)
            file_name = '성인키즈카테고리매출분석'
            file_path = SalesAnalysisLLM.OUTPUT_PATH_LLM_MD + file_name
            SalesAnalysisLLM.save_to_markdown(response, file_path)

        def brd_channel_sales(self):
            sql = """
                  WITH RDS AS (SELECT ANLYS_ON_OFF_CLS_NM
                                    , ANLYS_DIST_TYPE_NM
                                    , SALE_NML_SALE_AMT + SALE_RET_SALE_AMT AS SALES_CY
                                    , 0                                     AS SALES_PY
                               FROM PRCS.DB_PRDT A,
                                    PRCS.DB_SHOP B,
                                    PRCS.DB_SH_S_W C
                               WHERE A.PRDT_CD = C.PRDT_CD
                                 AND B.BRD_CD = C.BRD_CD
                                 AND B.SHOP_ID = C.SHOP_ID
                                 AND A.BRD_CD = 'X'
                                 AND END_DT = '2025-08-03'
                                 AND MNG_TYPE = 'A'
                                 AND ANAL_CNTRY = 'KO'
                               UNION ALL
                               SELECT ANLYS_ON_OFF_CLS_NM
                                    , ANLYS_DIST_TYPE_NM
                                    , 0
                                    , SALE_NML_SALE_AMT + SALE_RET_SALE_AMT AS SALES_PY
                               FROM PRCS.DB_PRDT A,
                                    PRCS.DB_SHOP B,
                                    PRCS.DB_SH_S_W C
                               WHERE A.PRDT_CD = C.PRDT_CD
                                 AND B.BRD_CD = C.BRD_CD
                                 AND B.SHOP_ID = C.SHOP_ID
                                 AND A.BRD_CD = 'X'
                                 AND END_DT = '2025-08-03'::DATE - 364
                                 AND MNG_TYPE = 'A'
                                 AND ANAL_CNTRY = 'KO')
                  SELECT ANLYS_ON_OFF_CLS_NM
                       , ANLYS_DIST_TYPE_NM
                       , SALES_CY
                       , SALES_PY
                       , CASE WHEN SALES_PY = 0 THEN NULL ELSE (ROUND(SALES_CY / SALES_PY, 2) * 100)::NUMERIC || '%' END AS GROWTH
                       , SALES_CY - SALES_PY                                                                             AS GAP
                  FROM (SELECT ANLYS_ON_OFF_CLS_NM
                             , ANLYS_DIST_TYPE_NM
                             , SUM(SALES_CY) AS SALES_CY
                             , SUM(SALES_PY) AS SALES_PY
                        FROM RDS
                        GROUP BY ANLYS_ON_OFF_CLS_NM, ANLYS_DIST_TYPE_NM
                        HAVING SUM(SALES_CY) != 0
                            OR SUM(SALES_PY) != 0)
                  ORDER BY ANLYS_DIST_TYPE_NM, SALES_CY \
                  """

            df = pl.read_database(sql, self.engine)
            records = df.to_dicts()

            prompt = f"""
            너는 비즈니스 분석가야.
            밑에 전달하는 데이터를 바탕으로 매출 분석해줘. 가이드라인 잘 따라줘. response text는 Markdown형태로 작성해줘. 

            ADULT_KIDS_NM은 성인, 키즈를 의미해
            ITEM_GROUP은 카테고리를 의미해
            SALES_CY_는 당해 매출을 의미해
            SALES_PY_는 전년 매출을 의미해
            GROWTH는 전년실적 대비율을 의미해
            GAP은 전년비 매출차이를 의미해

            <가이드라인>
            1. 성인,키즈별로 전년비 대비율이 높은 카테고리를 명시해줘
            2. 성인/키즈별 각 카테고리 매출비중을 명시해줘
            3. 추가적인 액션은 추천하지 않아도 돼.
            5. 한줄에 문장은 최대 100자까지만 쓰고, 줄바꿈 해줘
            6. 최대 줄은 30줄까지야. 그 이상은 쓰지마
            7. 성인분석 후 빈줄 삽입, 키즈분석 후 빈줄 삽입해줘
            8. 매출 숫자는 절대로 변형하면 안돼. 

            <데이터>
            {records}
            """

            # LLM호출후 저장
            response = SalesAnalysisLLM.send_message_claude(prompt)
            file_name = '채널매출분석'
            file_path = SalesAnalysisLLM.OUTPUT_PATH_LLM_MD + file_name
            SalesAnalysisLLM.save_to_markdown(response, file_path)

        def overall_brd_sales(self):
            # 3개 파일을 기반으로 종합분석 진행함.
            md_file_content = SalesAnalysisLLM.get_markdown_file_content(SalesAnalysisLLM.OUTPUT_PATH_LLM_MD + '사업부매출분석.md')
            md_file_content = md_file_content + '\n\n' + SalesAnalysisLLM.get_markdown_file_content(
                SalesAnalysisLLM.OUTPUT_PATH_LLM_MD + '성인키즈카테고리매출분석.md')
            md_file_content = md_file_content + '\n\n' + SalesAnalysisLLM.get_markdown_file_content(SalesAnalysisLLM.OUTPUT_PATH_LLM_MD + '채널매출분석.md')

            prompt = f"""
                        너는 비즈니스 분석가야.
                        밑에 전달하는 데이터를 바탕으로 매출을 종합적으로 분석해줘. 
                        response text는 Markdown형태로 작성해줘. 
                        
                        1. 전체 매출 현황 요약부터 시작해줘.
                        2. 부문별 성과 분석해줘
                        3. 핵심 성과 표인트를 카테고리와 채널 관점으로 분석해줘 
                        4. 결론으로 마무리해줘

                        <데이터>
                        {md_file_content}
                        """

            # LLM호출후 저장
            response = SalesAnalysisLLM.send_message_claude(prompt)
            file_name = '종합분석_브랜드주간매출_중국어버전'
            file_path = SalesAnalysisLLM.OUTPUT_PATH_LLM_MD + file_name
            SalesAnalysisLLM.save_to_markdown(response, file_path)

            return


if __name__ == '__main__':
    worker = SalesAnalysisLLM.Brand()
    # worker.sales()
    # worker.brd_adult_kids_category_sales()
    # worker.brd_channel_sales()
    worker.overall_brd_sales()

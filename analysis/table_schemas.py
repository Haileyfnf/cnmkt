"""
중국 마케팅 테이블 스키마 및 칼럼 설명
FNF.OS 스키마의 테이블 구조와 의미
"""

class TableSchemas:
    """테이블 스키마 및 칼럼 설명 클래스"""
    
    CHN_MKT_SCHEMA = {
        "table_name": "CHN_MKT",
        "description": "FNF 중국법인 인플루언서 마케팅 캠페인 데이터",
        "columns": {
            "NO": "캠페인 고유 번호",
            "PLATFORM": "플랫폼명 (도인/틱톡, 샤오홍슈 등)",
            "POSTWEEK": "게시 주차 정보",
            "POSTDATE": "게시 날짜",
            "KOL": "인플루언서/KOL 닉네임",
            "FANBASE": "팔로워 수 (팬베이스)",
            "BUDGET": "시딩 예산 (원)",
            "POSTLINK": "게시물 링크 URL",
            "VIEWER": "조회수 (뷰어 수)",
            "ENG": "인게이지먼트 (Engagement - 좋아요, 댓글, 공유 등)",
            "CATEGORY": "시딩한 아이템",
            "SESN": "시즌 정보",
            "CAMPAIGN": "캠페인명",
            "STYLE": "시딩한 제품 품번",
            "IMG": "콘텐츠 대표 이미지",
            "TIER": "인플루언서 티어 (TOP/MIDDLE/LEG/KOC)",
            "CPE": "참여당 비용 (Cost Per Engagement)",
        },
                 "key_metrics": {
             "engagement_rate": "참여율 = (ENG + VIEWER) / FANBASE * 100",
             "cpe_image": "이미지 컨텐츠 효율성 = BUDGET / ENG (참여수 기준)",
             "cpe_video": "영상 컨텐츠 효율성 = BUDGET / (ENG + VIEWER) (참여수+조회수 기준)",
             "efficiency": "예산 대비 조회수 = VIEWER / BUDGET",
             "content_performance": "컨텐츠 형식별 성과 측정 - 이미지: ENG 중심, 영상: ENG+VIEWER 중심"
         }
    }
    
    CHN_MKT_MEDIA_SCHEMA = {
        "table_name": "CHN_MKT_MEDIA", 
        "description": "FNF 중국법인 미디어 광고 캠페인 성과 데이터",
        "columns": {
            "CAMPAIGN": "캠페인 시즌",
            "DOMAIN": "시딩한 제품의 카테고리",
            "ITEM": "시딩한 아이템 코드",
            "MONTH": "월 정보",
            "WEEK": "주차 번호",
            "START_DT": "캠페인 시작일",
            "END_DT": "캠페인 종료일",
            "CHANNEL": "미디어 플랫폼 (샤오홍슈, 도인, IQIYI, YOUKU, WECHAT, WEIBO, OPPO 등)",
            "MEDIA": "세부 광고 미디어 상품명 (SEM, VIRAL ADS-CPE BIDDING, TOPVIEW-配送 등)",
            "BUDGET": "광고 예산 (원)",
            "EST_IMP": "목표 노출수 (Estimated Impressions)",
            "ACT_IMP": "실제 노출수 (Actual Impressions)",
            "IMP_ACHIEVE": "노출 달성률 (%) = ACT_IMP / EST_IMP * 100",
            "EST_CLICK": "목표 클릭수 (Estimated Clicks)",
            "ACT_CLICK": "실제 클릭수 (Actual Clicks)",
            "CLICK_ACHIEVE": "클릭 달성률 (%) = ACT_CLICK / EST_CLICK * 100",
            "EST_CTR": "목표 클릭률 (%) = EST_CLICK / EST_IMP * 100",
            "ACT_CTR": "실제 클릭률 (%) = ACT_CLICK / ACT_IMP * 100",
            "MLB_LY_AVG_CTR": "MLB 작년 평균 CTR 벤치마크",
            "INDUSTRY_BENCHMARK_CTR": "업계 벤치마크 CTR",
            "FILA_AVG_CTR": "FILA 평균 CTR 참고값",
            "NIKE_AVG_CTR": "NIKE 평균 CTR 참고값",
            "MLB_LY_AVG_CLICK": "MLB 작년 평균 클릭수",
            "INDUSTRY_BENCHMARK_CLICK": "업계 벤치마크 클릭수",
            "FILA_AVG_CLICK": "FILA 평균 클릭수",
            "NIKE_AVG_CLICK": "NIKE 평균 클릭수"
        },
        "key_metrics": {
            "achievement_gap": "달성률 차이 = 실제달성률 - 목표달성률",
            "ctr_performance": "CTR 성과 = ACT_CTR / INDUSTRY_BENCHMARK_CTR",
            "budget_efficiency": "예산 효율성 = ACT_CLICK / BUDGET"
        }
    }
    
    CHN_MKT_PR_SCHEMA = {
        "table_name": "CHN_MKT_PR",
        "description": "FNF 중국법인 PR 캠페인 데이터",
        "columns": {
            "MONTH": "월 정보",
            "DATE": "노출 날짜",
            "METHOD": "PR 방법 (BRAND AMBASSADOR, EXPOSURE-CELEBRITY 등)",
            "NO": "PR 캠페인 번호",
            "CAMPAGIN": "캠페인명 (오타: CAMPAIGN)",
            "MEDIA": "미디어 플랫폼(屈楚萧, Zzzzy_LOOK, 周翊然Studio 등)",
            "KOL": "인플루언서/셀러브리티 이름",
            "OA": "FNF에서 직접 PR 수행여부 - True/False",
            "CHANNEL": "채널 구분(Weibo, INS, Red 등)",
            "FOLLOWER": "팔로워 수",
            "TIER": "PR 티어",
            "IMP": "노출수 (Impressions)",
            "ENG": "인게이지먼트 (Engagement)",
            "FORMAT": "콘텐츠 형식 (Photo, Video 등)",
            "URL": "콘텐츠 URL"
        },
                 "key_metrics": {
             "engagement_rate_image": "이미지 컨텐츠 참여율 = ENG / FOLLOWER (팔로워 대비 참여수)", 
             "engagement_rate_video": "영상 컨텐츠 참여율 = (IMP + ENG) / FOLLOWER (팔로워 대비 노출수+참여수)",
             "follower_efficiency": "팔로워 대비 효율성 - 형식별 계산 방식 상이",
             "oa_vs_retainer": "OA vs retainer(대행사) 성과 비교",
             "content_performance_pr": "PR 컨텐츠 형식별 성과 - 이미지: ENG/FOLLOWER, 영상: (IMP+ENG)/FOLLOWER"
         }
    }
    
    @classmethod
    def get_table_description(cls, table_name):
        """테이블별 상세 설명 반환"""
        schemas = {
            "CHN_MKT": cls.CHN_MKT_SCHEMA,
            "CHN_MKT_MEDIA": cls.CHN_MKT_MEDIA_SCHEMA, 
            "CHN_MKT_PR": cls.CHN_MKT_PR_SCHEMA
        }
        return schemas.get(table_name, {})
    
    @classmethod
    def get_all_schemas_summary(cls):
        """모든 테이블 스키마 요약"""
        return f"""
        🗃️ FNF.OS 중국 마케팅 데이터 스키마 요약
        
        📊 CHN_MKT (인플루언서 마케팅)
        - 핵심: KOL, PLATFORM, TIER, FANBASE, VIEWER, ENG, CPE
        - 분석 포인트: 티어별 효율성, 플랫폼별 성과, 참여율 최적화
        
        📺 CHN_MKT_MEDIA (미디어 광고)  
        - 핵심: MEDIA, BUDGET, 예상vs실제(EST/ACT), 벤치마크 CTR
        - 분석 포인트: 달성률 분석, 벤치마크 비교, 예측 정확도
        
        📢 CHN_MKT_PR (PR 마케팅)
        - 핵심: METHOD, TIER, OA, FOLLOWER, IMP, ENG
        - 분석 포인트: PR 방법별 효과, OA vs Non-OA, 티어별 ROI
        """
    
    @classmethod
    def generate_analysis_context(cls, table_name):
        """분석용 컨텍스트 생성"""
        schema = cls.get_table_description(table_name)
        if not schema:
            return ""
            
        context = f"""
        📋 {schema['table_name']} 테이블 분석 컨텍스트
        
        🎯 목적: {schema['description']}
        
        📊 주요 칼럼 의미:
        """
        
        for col, desc in schema['columns'].items():
            context += f"        • {col}: {desc}\n"
            
        context += f"""
        📈 핵심 지표:
        """
        
        for metric, formula in schema['key_metrics'].items():
            context += f"        • {metric}: {formula}\n"
            
        return context

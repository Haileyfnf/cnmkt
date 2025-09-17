"""
SQL 데이터베이스 유틸리티 클래스
마케팅 캠페인 데이터 조회 및 처리
Snowflake 전용
"""

import polars as pl
from typing import Optional, Dict, Any, List
import logging
import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

logger = logging.getLogger(__name__)

try:
    from snowflake.sqlalchemy import URL
    from sqlalchemy import create_engine
    SNOWFLAKE_AVAILABLE = True
except ImportError:
    SNOWFLAKE_AVAILABLE = False
    logger.error("Snowflake 라이브러리가 설치되지 않았습니다. 'pip install snowflake-sqlalchemy' 실행하세요.")
    raise ImportError("Snowflake 라이브러리 설치 필요")


class SQLUtil:
    """Snowflake 데이터베이스 연결 및 쿼리 실행 유틸리티"""
    
    def __init__(self):
        """
        SQLUtil 초기화 - Snowflake 설정을 Config에서 자동 로드
        """
        if not SNOWFLAKE_AVAILABLE:
            raise ImportError("Snowflake 라이브러리가 필요합니다.")
        
        self.engine = self.get_snowflake_engine()
        logger.info("SQLUtil 초기화 완료 - Snowflake 연결")
    
    def __del__(self):
        """소멸자 - 엔진 해제"""
        if hasattr(self, 'engine') and self.engine:
            self.engine.dispose()
            logger.info("Snowflake 엔진 해제 완료")
    
    def execute_query(self, query: str) -> Optional[pl.DataFrame]:
        """
        SQL 쿼리 실행 및 Polars DataFrame 반환
        
        Args:
            query: 실행할 SQL 쿼리
            
        Returns:
            Polars DataFrame
        """
        try:
            df = pl.read_database(query, self.engine)
            logger.info(f"쿼리 실행 성공 - {len(df)}행 반환")
            return df
        except Exception as e:
            logger.error(f"쿼리 실행 오류: {e}")
            return None
    
    def get_influencer_campaigns(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> Optional[pl.DataFrame]:
        """
        인플루언서 캠페인 데이터 조회 (CHN_MKT 테이블)
        
        Args:
            start_date: 시작 날짜 (YYYY-MM-DD)
            end_date: 종료 날짜 (YYYY-MM-DD)
            
        Returns:
            Polars DataFrame
        """
        query = """
        SELECT 
            NO,
            PLATFORM,
            POSTWEEK,
            POSTDATE,
            KOL,
            FANBASE,
            BUDGET,
            POSTLINK,
            VIEWER,
            ENG,
            CATEGORY,
            SESN,
            CAMPAIGN,
            STYLE,
            TIER,
            CPE
        FROM FNF.OS.CHN_MKT
        WHERE 1=1
        """
        
        if start_date:
            query += f" AND POSTDATE >= '{start_date}'"
        
        if end_date:
            query += f" AND POSTDATE <= '{end_date}'"
        
        query += " ORDER BY POSTDATE DESC"
        
        return self.execute_query(query)
    
    def get_media_campaigns(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> Optional[pl.DataFrame]:
        """
        미디어 캠페인 데이터 조회 (CHN_MKT_MEDIA 테이블)
        
        Args:
            start_date: 시작 날짜 (YYYY-MM-DD)
            end_date: 종료 날짜 (YYYY-MM-DD)
            
        Returns:
            Polars DataFrame
        """
        query = """
        SELECT 
            CAMPAIGN,
            DOMAIN,
            ITEM,
            MONTH,
            WEEK,
            START_DT,
            END_DT,
            CHANNEL,
            MEDIA,
            BUDGET,
            EST_IMP,
            ACT_IMP,
            IMP_ACHIEVE,
            EST_CLICK,
            ACT_CLICK,
            CLICK_ACHIEVE,
            EST_CTR,
            ACT_CTR,
            MLB_LY_AVG_CTR,
            INDUSTRY_BENCHMARK_CTR,
            FILA_AVG_CTR,
            NIKE_AVG_CTR
        FROM FNF.OS.CHN_MKT_MEDIA
        WHERE 1=1
        """
        
        if start_date:
            query += f" AND START_DT >= '{start_date}'"
        
        if end_date:
            query += f" AND END_DT <= '{end_date}'"
        
        query += " ORDER BY START_DT DESC"
        
        return self.execute_query(query)
    
    def get_pr_campaigns(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> Optional[pl.DataFrame]:
        """
        PR 캠페인 데이터 조회 (CHN_MKT_PR 테이블)
        
        Args:
            start_date: 시작 날짜 (YYYY-MM-DD)
            end_date: 종료 날짜 (YYYY-MM-DD)
            
        Returns:
            Polars DataFrame
        """
        query = """
        SELECT 
            MONTH,
            DATE,
            METHOD,
            NO,
            CAMPAGIN as CAMPAIGN,
            MEDIA,
            KOL,
            OA,
            CHANNEL,
            FOLLOWER,
            TIER,
            IMP,
            ENG,
            FORMAT,
            URL,
        FROM FNF.OS.CHN_MKT_PR
        WHERE 1=1
        """
        
        if start_date:
            query += f" AND DATE >= '{start_date}'"
        
        if end_date:
            query += f" AND DATE <= '{end_date}'"
        
        query += " ORDER BY DATE DESC"
        
        return self.execute_query(query)
    
    def get_brand_performance(self, brand_name: Optional[str] = None) -> Optional[pl.DataFrame]:
        """
        캠페인별 성과 데이터 조회 (중국 마케팅 데이터)
        
        Args:
            brand_name: 특정 캠페인명 (선택사항)
            
        Returns:
            Polars DataFrame
        """
        query = """
        SELECT 
            CAMPAIGN,
            PLATFORM,
            COUNT(DISTINCT KOL) as influencer_count,
            SUM(BUDGET) as total_budget,
            SUM(VIEWER) as total_viewer,
            SUM(ENG) as total_engagement,
            AVG(FANBASE) as avg_fanbase,
            AVG(CASE WHEN BUDGET > 0 AND ENG > 0 THEN BUDGET::FLOAT / ENG ELSE 0 END) as avg_cpe_image,
            AVG(CASE WHEN BUDGET > 0 AND (ENG + VIEWER) > 0 THEN BUDGET::FLOAT / (ENG + VIEWER) ELSE 0 END) as avg_cpe_video
        FROM FNF.OS.CHN_MKT
        WHERE CAMPAIGN IS NOT NULL 
          AND CAMPAIGN != ''
          AND POSTDATE >= '2025-07-01' 
          AND POSTDATE < '2025-08-01'
        """
        
        if brand_name:
            query += f" AND CAMPAIGN = '{brand_name}'"
        
        query += " GROUP BY CAMPAIGN, PLATFORM ORDER BY total_budget DESC"
        
        return self.execute_query(query)
    
    def get_channel_performance(self) -> Optional[pl.DataFrame]:
        """
        플랫폼별 성과 데이터 조회 (중국 마케팅 데이터)
        
        Returns:
            Polars DataFrame
        """
        query = """
        SELECT 
            PLATFORM,
            COUNT(DISTINCT CAMPAIGN) as campaign_count,
            COUNT(DISTINCT KOL) as influencer_count,
            SUM(BUDGET) as total_budget,
            SUM(VIEWER) as total_viewer,
            SUM(ENG) as total_engagement,
            AVG(FANBASE) as avg_fanbase,
            AVG(CASE WHEN BUDGET > 0 AND ENG > 0 THEN BUDGET::FLOAT / ENG ELSE 0 END) as avg_cpe_image,
            AVG(CASE WHEN BUDGET > 0 AND (ENG + VIEWER) > 0 THEN BUDGET::FLOAT / (ENG + VIEWER) ELSE 0 END) as avg_cpe_video
        FROM FNF.OS.CHN_MKT
        WHERE PLATFORM IS NOT NULL 
          AND PLATFORM != ''
          AND KOL IS NOT NULL 
          AND KOL != ''
          AND CAMPAIGN IS NOT NULL 
          AND CAMPAIGN != ''
          AND POSTDATE >= '2025-07-01' 
          AND POSTDATE < '2025-08-01'
        GROUP BY PLATFORM
        ORDER BY total_budget DESC
        """
        
        return self.execute_query(query)
    
    def get_influencer_tier_analysis(self) -> Optional[pl.DataFrame]:
        """
        인플루언서 티어별 성과 분석 (TOP/MIDDLE/LEG/KOC)
        
        Returns:
            Polars DataFrame
        """
        query = """
        SELECT 
            PLATFORM,
            TIER,
            COUNT(DISTINCT CAMPAIGN) as campaign_count,
            COUNT(DISTINCT KOL) as influencer_count,
            SUM(BUDGET) as total_budget,
            -- 조회수 (VIEWER)
            SUM(VIEWER) as total_viewer,
            -- 인게이지먼트트수 (ENG - 좋아요, 댓글, 공유 등)
            SUM(ENG) as total_engagement,
            -- 총 상호작용 (조회수 + 인게이지먼트수)
            SUM(VIEWER + ENG) as total_interaction,
            AVG(FANBASE) as avg_fanbase,
            AVG(CPE) as avg_cpe,
            -- 이미지 컨텐츠 효율성 (jpg, png, jpeg, gif 확장자)
            AVG(CASE 
                WHEN (IMG LIKE '%.jpg' OR IMG LIKE '%.jpeg' OR IMG LIKE '%.png' OR IMG LIKE '%.gif') 
                AND BUDGET > 0 AND ENG > 0 
                THEN BUDGET::FLOAT / ENG 
                ELSE NULL 
            END) as avg_cpe_image,
            -- 영상 컨텐츠 효율성 (mp4, mov, avi 등 확장자)
            AVG(CASE 
                WHEN (IMG LIKE '%.mp4' OR IMG LIKE '%.mov' OR IMG LIKE '%.avi' OR IMG LIKE '%.wmv' OR IMG LIKE '%.flv') 
                AND BUDGET > 0 AND (ENG + VIEWER) > 0 
                THEN BUDGET::FLOAT / (ENG + VIEWER) 
                ELSE NULL 
            END) as avg_cpe_video,
            -- 총 예산 대비 총 인게이지먼트 효율 (%)
            CASE WHEN SUM(BUDGET) > 0 THEN (SUM(ENG)::FLOAT / SUM(BUDGET)) * 100 ELSE 0 END as engagement_per_budget
        FROM FNF.OS.CHN_MKT
        WHERE TIER IS NOT NULL 
          AND TIER != ''
          AND KOL IS NOT NULL 
          AND KOL != ''
          AND CAMPAIGN IS NOT NULL 
          AND CAMPAIGN != ''
          AND POSTDATE >= '2025-07-01' 
          AND POSTDATE < '2025-08-01'
        GROUP BY PLATFORM, TIER
        ORDER BY PLATFORM, 
                 CASE TIER 
                     WHEN 'TOP' THEN 1 
                     WHEN 'MIDDLE' THEN 2 
                     WHEN 'LEG' THEN 3 
                     WHEN 'KOC' THEN 4 
                     ELSE 5
                 END
        """
        
        return self.execute_query(query)
    
    def get_content_type_analysis(self) -> Optional[pl.DataFrame]:
        """
        컨텐츠 형식별 효율성 분석 (이미지 vs 영상)
        
        Returns:
            Polars DataFrame
        """
        query = """
        SELECT 
            PLATFORM,
            TIER,
            -- IMG 필드를 기준으로 컨텐츠 타입 추정 (실제 비즈니스 로직에 따라 조정 필요)
            CASE 
                WHEN IMG IS NOT NULL AND IMG != '' THEN 'IMAGE'
                ELSE 'VIDEO' 
            END as content_type,
            COUNT(*) as campaign_count,
            SUM(BUDGET) as total_budget,
            SUM(VIEWER) as total_viewer,
            SUM(ENG) as total_engagement,
            -- 이미지: ENG 기준 효율성
            AVG(CASE 
                WHEN IMG IS NOT NULL AND IMG != '' AND ENG > 0 
                THEN BUDGET::FLOAT / ENG 
                ELSE NULL 
            END) as image_efficiency,
            -- 영상: ENG + VIEWER 기준 효율성
            AVG(CASE 
                WHEN (IMG IS NULL OR IMG = '') AND (ENG + VIEWER) > 0 
                THEN BUDGET::FLOAT / (ENG + VIEWER) 
                ELSE NULL 
            END) as video_efficiency,
            -- 전체 참여율
        FROM FNF.OS.CHN_MKT
        WHERE TIER IS NOT NULL 
          AND TIER != ''
          AND BUDGET > 0
          AND POSTDATE >= '2025-07-01' 
          AND POSTDATE < '2025-08-01'
        GROUP BY PLATFORM, TIER, content_type
        ORDER BY PLATFORM, TIER, content_type
        """
        
        return self.execute_query(query)
    
    def get_media_channel_analysis(self) -> Optional[pl.DataFrame]:
        """
        미디어 채널별 성과 분석
        
        Returns:
            Polars DataFrame
        """
        query = """
        SELECT 
            MEDIA,
            CHANNEL,
            COUNT(*) as campaign_count,
            SUM(BUDGET) as total_budget,
            SUM(EST_IMP) as total_est_impressions,
            SUM(ACT_IMP) as total_act_impressions,
            SUM(EST_CLICK) as total_est_clicks,
            SUM(ACT_CLICK) as total_act_clicks,
            AVG(IMP_ACHIEVE) as avg_impression_achievement,
            AVG(CLICK_ACHIEVE) as avg_click_achievement,
            AVG(ACT_CTR) as avg_actual_ctr,
            AVG(EST_CTR) as avg_estimated_ctr,
            AVG(MLB_LY_AVG_CTR) as mlb_benchmark_ctr,
            AVG(INDUSTRY_BENCHMARK_CTR) as industry_benchmark_ctr
        FROM FNF.OS.CHN_MKT_MEDIA
        WHERE MEDIA IS NOT NULL 
          AND MEDIA != ''
          AND START_DT >= '2025-07-01' 
          AND START_DT < '2025-08-01'
        GROUP BY MEDIA, CHANNEL
        ORDER BY total_budget DESC
        """
        
        return self.execute_query(query)
    
    def get_pr_method_analysis(self) -> Optional[pl.DataFrame]:
        """
        PR 방법별 성과 분석
        
        Returns:
            Polars DataFrame
        """
        query = """
        SELECT 
            METHOD,
            TIER,
            COUNT(*) as campaign_count,
            COUNT(DISTINCT KOL) as unique_kol_count,
            SUM(IMP) as total_impressions,
            SUM(ENG) as total_engagement,
            AVG(FOLLOWER) as avg_follower,
            -- 기존 참여율 (IMP 대비)
            -- 이미지 컨텐츠: 팔로워 대비 인게이지먼트수
            AVG(CASE 
                WHEN FORMAT = 'Photo' AND FOLLOWER > 0 
                THEN ENG::FLOAT / FOLLOWER 
                ELSE NULL 
            END) as avg_engagement_rate_image,
            -- 영상 컨텐츠: 팔로워 대비 (노출수 + 인게이지먼트수)
            AVG(CASE 
                WHEN FORMAT = 'Video' AND FOLLOWER > 0 
                THEN (IMP + ENG)::FLOAT / FOLLOWER 
                ELSE NULL 
            END) as avg_engagement_rate_video,
            COUNT(CASE WHEN OA = TRUE THEN 1 END) as oa_count,
            COUNT(CASE WHEN OA = FALSE THEN 1 END) as retainer_count
        FROM FNF.OS.CHN_MKT_PR
        WHERE METHOD IS NOT NULL 
          AND METHOD != ''
          AND DATE >= '2025-07-01' 
          AND DATE < '2025-08-01'
        GROUP BY METHOD, TIER
        ORDER BY total_engagement DESC
        """
        
        return self.execute_query(query)
    
    def get_pr_content_type_analysis(self) -> Optional[pl.DataFrame]:
        """
        PR 컨텐츠 형식별 효율성 분석 (이미지 vs 영상)
        
        Returns:
            Polars DataFrame
        """
        query = """
        SELECT 
            METHOD,
            TIER,
            FORMAT as content_format,
            CHANNEL,
            COUNT(*) as campaign_count,
            COUNT(DISTINCT KOL) as unique_kol_count,
            SUM(IMP) as total_impressions,
            SUM(ENG) as total_engagement,
            AVG(FOLLOWER) as avg_follower,
            -- 이미지: 팔로워 대비 인게이지먼트수
            CASE 
                WHEN FORMAT = 'Photo' THEN AVG(CASE WHEN FOLLOWER > 0 THEN ENG::FLOAT / FOLLOWER ELSE 0 END)
                ELSE NULL 
            END as photo_efficiency,
            -- 영상: 팔로워 대비 (노출수 + 인게이지먼트수)
            CASE 
                WHEN FORMAT = 'Video' THEN AVG(CASE WHEN FOLLOWER > 0 THEN (IMP + ENG)::FLOAT / FOLLOWER ELSE 0 END)
                ELSE NULL 
            END as video_efficiency,
            -- 전체 기본 참여율
            COUNT(CASE WHEN OA = TRUE THEN 1 END) as oa_count,
            COUNT(CASE WHEN OA = FALSE THEN 1 END) as retainer_count
        FROM FNF.OS.CHN_MKT_PR
        WHERE METHOD IS NOT NULL 
          AND METHOD != ''
          AND FORMAT IS NOT NULL
          AND FORMAT != ''
          AND DATE >= '2025-07-01' 
          AND DATE < '2025-08-01'
        GROUP BY METHOD, TIER, FORMAT, CHANNEL
        ORDER BY METHOD, TIER, FORMAT
        """
        
        return self.execute_query(query)
    
    def get_platform_comprehensive_analysis(self) -> Optional[pl.DataFrame]:
        """
        플랫폼별 종합 분석 (인플루언서 + 미디어 + PR)
        
        Returns:
            Polars DataFrame
        """
        query = """
        WITH influencer_data AS (
            SELECT 
                PLATFORM,
                'INFLUENCER' as marketing_type,
                COUNT(*) as campaign_count,
                SUM(BUDGET) as total_budget,
                SUM(VIEWER) as total_reach,
                SUM(ENG) as total_engagement,
            FROM FNF.OS.CHN_MKT
            WHERE PLATFORM IS NOT NULL
            AND POSTDATE >= '2025-07-01' 
            AND POSTDATE < '2025-08-01'
            GROUP BY PLATFORM
        ),
        media_data AS (
            SELECT 
                MEDIA as PLATFORM,
                'MEDIA' as marketing_type,
                COUNT(*) as campaign_count,
                SUM(BUDGET) as total_budget,
                SUM(ACT_IMP) as total_reach,
                SUM(ACT_CLICK) as total_engagement,
            FROM FNF.OS.CHN_MKT_MEDIA
            WHERE MEDIA IS NOT NULL
            AND START_DT >= '2025-07-01' 
            AND START_DT < '2025-08-01'
            GROUP BY MEDIA
        ),
        pr_data AS (
            SELECT 
                COALESCE(MEDIA, '기타') as PLATFORM,
                'PR' as marketing_type,
                COUNT(*) as campaign_count,
                0 as total_budget,
                SUM(IMP) as total_reach,
                SUM(ENG) as total_engagement,
            FROM FNF.OS.CHN_MKT_PR
            WHERE DATE >= '2025-07-01' 
            AND DATE < '2025-08-01'
            GROUP BY COALESCE(MEDIA, '기타')
        )
        
        SELECT * FROM influencer_data
        UNION ALL
        SELECT * FROM media_data
        UNION ALL
        SELECT * FROM pr_data
        
        ORDER BY PLATFORM, marketing_type
        """
        
        return self.execute_query(query)
    
    @staticmethod
    def get_snowflake_engine():
        """
        Snowflake 엔진 생성 (sales_analysis.py 호환성)
        
        Returns:
            SQLAlchemy engine for Snowflake
        """
        if not SNOWFLAKE_AVAILABLE:
            raise ImportError("Snowflake 라이브러리가 설치되지 않았습니다. 'pip install snowflake-sqlalchemy' 실행하세요.")
        
        if not all([
            os.getenv('SNOWFLAKE_ACCOUNT'),
            os.getenv('SNOWFLAKE_USER'), 
            os.getenv('SNOWFLAKE_PASSWORD'),
            os.getenv('SNOWFLAKE_DATABASE'),
            os.getenv('SNOWFLAKE_SCHEMA'),
            os.getenv('SNOWFLAKE_WAREHOUSE')
        ]):
            raise ValueError("Snowflake 연결 정보가 완전하지 않습니다. .env 파일에 SNOWFLAKE_* 설정을 확인하세요.")
    
        try:
            engine = create_engine(URL(
                account=os.getenv('SNOWFLAKE_ACCOUNT'),
                user=os.getenv('SNOWFLAKE_USER'),
                password=os.getenv('SNOWFLAKE_PASSWORD'),
                database=os.getenv('SNOWFLAKE_DATABASE'),
                schema=os.getenv('SNOWFLAKE_SCHEMA'),
                warehouse=os.getenv('SNOWFLAKE_WAREHOUSE'),
            ))
            
            logger.info("Snowflake 엔진 생성 성공")
            return engine
            
        except Exception as e:
            logger.error(f"Snowflake 엔진 생성 실패: {e}")
            raise
    


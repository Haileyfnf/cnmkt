"""
중국 마케팅 캠페인 분석 시스템 (실제 테이블 구조 기반)
FNF.OS 스키마의 CHN_MKT, CHN_MKT_MEDIA, CHN_MKT_PR 테이블 활용
"""

import anthropic
from utils import SQLUtil
from analysis.table_schemas import TableSchemas
import polars as pl
import os
from datetime import datetime
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()


class ChinaMarketingAnalysisLLM:
    """중국 마케팅 캠페인 분석을 위한 LLM 클래스"""
    
    CURRENT_MODULE_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/analysis/'
    OUTPUT_PATH_LLM_MD = CURRENT_MODULE_PATH + '/output_md/'
    
    @staticmethod
    def test_anthropic_connection():
        """Anthropic API 연결 테스트"""
        try:
            print("🔍 Anthropic API 연결 테스트 중...")
            client = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
            
            # 간단한 테스트 요청
            response = client.messages.create(
                model=os.getenv('ANTHROPIC_MODEL_VERSION', 'claude-sonnet-4-20250514'),
                max_tokens=10,
                messages=[{"role": "user", "content": "테스트"}]
            )
            
            print("✅ Anthropic API 연결 성공")
            return True
            
        except Exception as e:
            print(f"❌ Anthropic API 연결 실패: {e}")
            print("💡 해결 방법:")
            print("  1. .env 파일에 ANTHROPIC_API_KEY가 올바르게 설정되어 있는지 확인")
            print("  2. API 키가 유효한지 확인")
            print("  3. 인터넷 연결 상태 확인")
            return False
    
    @staticmethod
    def send_message_anthropic(prompt):
        """Anthropic API 호출"""
        try:
            client = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
            
            response = client.messages.create(
                model=os.getenv('ANTHROPIC_MODEL_VERSION', 'claude-sonnet-4-20250514'),
                max_tokens=int(os.getenv('MAX_TOKENS', '4000')),
                temperature=float(os.getenv('TEMPERATURE', '0.7')),
                messages=[{"role": "user", "content": prompt}]
            )
            
            return response.content[0].text.strip()
            
        except Exception as e:
            print(f"❌ Anthropic API 호출 오류: {e}")
            return f"Anthropic API 오류: {e}"
    
    @staticmethod
    def save_to_markdown(content, filename):
        """텍스트를 마크다운 파일로 저장"""
        try:
            # 출력 디렉토리 생성
            os.makedirs(ChinaMarketingAnalysisLLM.OUTPUT_PATH_LLM_MD, exist_ok=True)
            
            # 헤더 추가
            header = f"""# {filename}

**생성일**: {datetime.now().strftime('%Y년 %m월 %d일 %H:%M')}
**분석 시스템**: 중국 마케팅 캠페인 AI 분석 시스템 (FNF 데이터 기반)

---

"""
            
            with open(f"{ChinaMarketingAnalysisLLM.OUTPUT_PATH_LLM_MD}{filename}.md", "w", encoding="utf-8") as f:
                f.write(header + content)
            print(f"파일 저장 완료: {filename}.md")
        except Exception as e:
            print(f"저장 실패: {e}")
    
    @staticmethod
    def get_markdown_file_content(file_path):
        """마크다운 파일 내용 읽기"""
        with open(file_path, 'r', encoding='utf-8') as f:
            markdown_content = f.read()
        return markdown_content
    
    # 중국 마케팅 캠페인 분석
    class ChinaMarketing:
        """중국 마케팅 캠페인 분석 클래스 (실제 FNF 테이블 기반)"""
        
        def __init__(self):
            """초기화 - Snowflake SQLUtil 연결"""
            # 연결 테스트 먼저 수행
            if not self.test_all_connections():
                raise ConnectionError("❌ 필수 연결 테스트 실패 - 프로그램을 종료합니다.")
            
            self.sql_util = SQLUtil()
        
        def __del__(self):
            """소멸자 - 엔진 해제"""
            # SQLUtil 자체적으로 __del__ 메서드에서 엔진 해제 처리
            pass
        
        def test_snowflake_connection(self):
            """Snowflake 연결 테스트"""
            try:
                print("🔍 Snowflake 연결 테스트 중...")
                
                # 임시 SQLUtil 인스턴스로 연결 테스트
                temp_sql_util = SQLUtil()
                
                # 간단한 테스트 쿼리 실행
                test_query = "SELECT 1 as test_connection"
                result = temp_sql_util.execute_query(test_query)
                
                if result is not None and len(result) > 0:
                    print("✅ Snowflake 연결 성공")
                    return True
                else:
                    print("❌ Snowflake 연결 실패: 쿼리 결과가 없습니다")
                    return False
                    
            except Exception as e:
                print(f"❌ Snowflake 연결 실패: {e}")
                print("💡 해결 방법:")
                print("  1. .env 파일에 SNOWFLAKE_* 설정이 올바른지 확인")
                print("  2. Snowflake 계정 정보 및 권한 확인")
                print("  3. 네트워크 연결 및 방화벽 설정 확인")
                print("  4. FNF 데이터베이스 및 OS 스키마 접근 권한 확인")
                return False
        
        def test_all_connections(self):
            """모든 연결 테스트 (Anthropic + Snowflake)"""
            print("🔧 연결 테스트 시작...")
            print("=" * 50)
            
            # Anthropic 연결 테스트
            anthropic_ok = ChinaMarketingAnalysisLLM.test_anthropic_connection()
            
            # Snowflake 연결 테스트
            snowflake_ok = self.test_snowflake_connection()
            
            print("=" * 50)
            
            if anthropic_ok and snowflake_ok:
                print("✅ 모든 연결 테스트 통과!")
                print("🚀 분석 시스템 시작 준비 완료")
                return True
            else:
                print("❌ 연결 테스트 실패")
                if not anthropic_ok:
                    print("  - Anthropic API 연결 불가")
                if not snowflake_ok:
                    print("  - Snowflake DB 연결 불가")
                print("\n🛑 필수 연결이 실패했으므로 프로그램을 종료합니다.")
                return False
        
        def influencer_analysis(self):
            """인플루언서 마케팅 분석 (CHN_MKT 테이블 기반 - 2025년 7월)"""
            print("🎯 인플루언서 분석 시작...")
            
            # 인플루언서 티어별 성과 데이터 조회
            df = self.sql_util.get_influencer_tier_analysis()
            if df is None:
                print("❌ 인플루언서 데이터 조회 실패")
                return None
            
            records = df.to_dicts()
            
            # 테이블 스키마 컨텍스트 생성
            schema_context = TableSchemas.generate_analysis_context("CHN_MKT")
            
            # LLM 분석 프롬프트 (스키마 정보 포함)
            prompt = f"""
            너는 패션기업인 FNF의 중국 법인 인플루언서 마케팅 전문 분석가야.
            밑에 전달하는 중국 FNF의 2025년 7월 인플루언서 티어별 데이터를 바탕으로 분석해줘. response text는 Markdown형태로 작성해줘.

            �� 분석 기간: 2025년 7월 1일 ~ 7월 31일

            {schema_context}

            📊 분석 데이터 설명:
            • PLATFORM: 플랫폼명 (도인/틱톡, 샤오홍슈 등)
            • TIER: 인플루언서 티어 (TOP/MIDDLE/LEG/KOC)
            • campaign_count: 캠페인 수 (DISTINCT CAMPAIGN)
            • influencer_count: 해당 티어의 인플루언서 수 (DISTINCT KOL)
            • total_budget: 총 예산 (RMB)
            
            ⚠️ **총 인플루언서 수 계산 주의사항**:
            - influencer_count는 각 티어별 수치이므로, 전체 총합이 아님
            - 전체 고유 인플루언서 수는 모든 티어의 고유 인플루언서를 합산해야 함
            - **중요**: 같은 인플루언서가 여러 티어에 있을 수 있으므로, 단순 합산이 아닌 고유 인플루언서 수를 계산해야 함
            - **정확한 계산 방법**: 데이터에서 모든 KOL을 추출한 후 중복 제거하여 카운팅
            • total_viewer: 총 조회수 (VIEWER 합계)
            • total_engagement: 총 인게이지먼트수 (ENG 합계 - 좋아요, 댓글, 공유 등)
            • total_interaction: 총 상호작용 (조회수 + 인게이지먼트수)
            • avg_fanbase: 평균 팔로워 수 (FANBASE)
            • avg_cpe: 평균 인게이지먼트당 비용 (CPE 칼럼의 평균값)
            • engagement_per_budget: 총 예산 대비 총 인게이지먼트 효율 (%) - (총 인게이지먼트수 / 총 예산) × 100

            ⚠️ 중요: 컨텐츠 형식별 효율성 측정 기준
            - avg_cpe_image: 이미지 컨텐츠 효율성 (jpg, png, jpeg, gif 확장자 - ENG 대비 비용)
            - avg_cpe_video: 영상 컨텐츠 효율성 (mp4, mov, avi 등 확장자 - ENG + VIEWER 대비 비용)

            <분석 가이드라인>
            1. 플랫폼별(도인/틱톡, 샤오홍슈) 인플루언서 티어별 성과를 비교 분석해줘
            2. TOP/MIDDLE/LEG/KOC 티어별 효율성과 ROI 특성을 구체적으로 비교해줘
            3. **컨텐츠 형식별 효율성 분석** (핵심):
               - 이미지 컨텐츠: avg_cpe_image 값으로 인게이지먼트수 대비 비용 효율성 분석
               - 영상 컨텐츠: avg_cpe_video 값으로 (인게이지먼트수+조회수) 대비 비용 효율성 분석
               - 각 형식별 최적 티어와 플랫폼 조합 제시
            4. 팔로워 수(FANBASE) 대비 실제 조회수(VIEWER)와 인게이지먼트수(ENG) 성과 분석해줘
            5. 중국 인플루언서 마케팅 트렌드와 연관지어 실용적 인사이트 제공해줘
            6. 각 티어별 최적 활용 시나리오와 예산 배분 전략을 제시해줘
            7. 한 줄에 최대 100자, 최대 50줄까지 작성해줘
            8. **중요**: 숫자는 절대로 변형하지 마라. 데이터에서 제공된 정확한 수치를 그대로 사용해줘
            9. **총 인플루언서 수**: 데이터의 KOL 칼럼에서 중복 없이 카운팅해서 계산해줘 (influencer_count 칼럼의 단순 합산이 아님)
            10. 플랫폼별, 티어별 분석 후 빈줄 삽입해줘

            <실제 데이터>
            {records}
            """
            
            # LLM 호출 후 저장
            response = ChinaMarketingAnalysisLLM.send_message_anthropic(prompt)
            file_name = '중국_인플루언서_분석'
            ChinaMarketingAnalysisLLM.save_to_markdown(response, file_name)
            
            return response
        
        def content_type_analysis(self):
            """컨텐츠 형식별 효율성 분석 (이미지 vs 영상)"""
            print("📸 컨텐츠 형식별 분석 시작...")
            
            # 컨텐츠 형식별 성과 데이터 조회
            df = self.sql_util.get_content_type_analysis()
            if df is None:
                print("❌ 컨텐츠 형식별 데이터 조회 실패")
                return None
            
            records = df.to_dicts()
            
            # 테이블 스키마 컨텍스트 생성
            schema_context = TableSchemas.generate_analysis_context("CHN_MKT")
            
            # LLM 분석 프롬프트
            prompt = f"""
            너는 컨텐츠 마케팅 효율성 전문 분석가야.
            밑에 전달하는 FNF의 컨텐츠 형식별(이미지 vs 영상) 효율성 데이터를 바탕으로 분석해줘. response text는 Markdown형태로 작성해줘.

            {schema_context}

            📊 컨텐츠 형식별 효율성 데이터:
            • content_type: 컨텐츠 형식 (IMAGE/VIDEO)
            • PLATFORM: 플랫폼 (도인/틱톡, 샤오홍슈)
            • TIER: 인플루언서 티어 (TOP/MIDDLE/LEG/KOC)
            • campaign_count: 캠페인 수
            • total_budget: 총 예산
            • total_viewer: 총 조회수
            • total_engagement: 총 참여수
            • image_efficiency: 이미지 효율성 (BUDGET / ENG) - 낮을수록 효율적
            • video_efficiency: 영상 효율성 (BUDGET / (ENG + VIEWER)) - 낮을수록 효율적

            ⚠️ 핵심 분석 포인트:
            - 이미지: ENG(참여수) 대비 비용 효율성 중심
            - 영상: ENG(참여수) + VIEWER(조회수) 대비 비용 효율성 중심

            <분석 가이드라인>
            1. 이미지 vs 영상 컨텐츠의 효율성 비교 (플랫폼별, 티어별)
            2. 각 컨텐츠 형식에서 가장 효율적인 티어와 플랫폼 조합 식별
            3. 컨텐츠 형식별 예산 배분 전략 제시
            4. 도인(영상 중심) vs 샤오홍슈(이미지 중심) 플랫폼 특성 반영
            5. 티어별 컨텐츠 형식 최적화 방안 제시
            6. 한 줄에 최대 100자, 최대 40줄까지 작성해줘
            7. 숫자는 절대로 변형하지 마라

            <실제 데이터>
            {records}
            """
            
            # LLM 호출 후 저장
            response = ChinaMarketingAnalysisLLM.send_message_anthropic(prompt)
            file_name = '컨텐츠_형식별_효율성_분석'
            ChinaMarketingAnalysisLLM.save_to_markdown(response, file_name)
            
            return response
        
        def media_analysis(self):
            """미디어 마케팅 분석 (CHN_MKT_MEDIA 테이블 기반)"""
            print("📺 미디어 분석 시작...")
            
            # 미디어 채널별 성과 데이터 조회
            df = self.sql_util.get_media_channel_analysis()
            if df is None:
                print("❌ 미디어 데이터 조회 실패")
                return None
            
            records = df.to_dicts()
            
            # 테이블 스키마 컨텍스트 생성
            schema_context = TableSchemas.generate_analysis_context("CHN_MKT_MEDIA")
            
            # LLM 분석 프롬프트 (스키마 정보 포함)
            prompt = f"""
            너는 중국 디지털 미디어 마케팅 전문가야.
            밑에 전달하는 FNF의 실제 미디어 채널별 데이터를 바탕으로 분석해줘. response text는 Markdown형태로 작성해줘.

            {schema_context}

            MEDIA: 미디어 플랫폼 (샤오홍슈, 도인, IQIYI, YOUKU, WECHAT, WEIBO, OPPO 등)
            CHANNEL: 채널 구분
            campaign_count: 캠페인 수
            total_budget: 총 예산
            total_est_impressions: 총 예상 노출수 (EST_IMP)
            total_act_impressions: 총 실제 노출수 (ACT_IMP)
            total_est_clicks: 총 예상 클릭수 (EST_CLICK)
            total_act_clicks: 총 실제 클릭수 (ACT_CLICK)
            avg_impression_achievement: 평균 노출 달성률 (IMP_ACHIEVE)
            avg_click_achievement: 평균 클릭 달성률 (CLICK_ACHIEVE)
            avg_actual_ctr: 평균 실제 CTR (ACT_CTR)
            avg_estimated_ctr: 평균 예상 CTR (EST_CTR)
            mlb_benchmark_ctr: MLB 벤치마크 CTR
            industry_benchmark_ctr: 업계 벤치마크 CTR

            <분석 가이드라인>
            1. 미디어 플랫폼별 성과를 예산 효율성과 달성률 관점에서 분석해줘
            2. 예상 vs 실제 성과 차이를 통한 예측 정확도와 플랫폼 안정성 분석해줘
            3. 업계 벤치마크 대비 성과를 통한 경쟁력 분석해줘
            4. 각 플랫폼의 고유 특성과 타겟 오디언스 매칭도를 분석해줘
            5. 플랫폼별 최적 캠페인 유형과 예산 배분 전략 제시해줘
            6. 중국 미디어 생태계 트렌드와 연관지어 인사이트 제공해줘
            7. 한 줄에 최대 100자, 최대 50줄까지 작성해줘
            8. 숫자는 절대로 변형하지 마라
            9. 플랫폼별 분석 후 빈줄 삽입해줘

            <데이터>
            {records}
            """
            
            # LLM 호출 후 저장
            response = ChinaMarketingAnalysisLLM.send_message_anthropic(prompt)
            file_name = '중국_미디어_분석'
            ChinaMarketingAnalysisLLM.save_to_markdown(response, file_name)
            
            return response
        
        def pr_analysis(self):
            """PR 마케팅 분석 (CHN_MKT_PR 테이블 기반)"""
            print("📢 PR 분석 시작...")
            
            # PR 방법별 성과 데이터 조회
            df = self.sql_util.get_pr_method_analysis()
            if df is None:
                print("❌ PR 데이터 조회 실패")
                return None
            
            records = df.to_dicts()
            
            # 테이블 스키마 컨텍스트 생성
            schema_context = TableSchemas.generate_analysis_context("CHN_MKT_PR")
            
            # LLM 분석 프롬프트 (스키마 정보 포함)
            prompt = f"""
            너는 중국 PR 및 브랜드 마케팅 전문가야.
            밑에 전달하는 FNF의 실제 PR 방법별 데이터를 바탕으로 분석해줘. response text는 Markdown형태로 작성해줘.

            {schema_context}

            📊 PR 방법별 효율성 데이터:
            • METHOD: PR 방법 (BRAND AMBASSADOR, EXPOSURE-CELEBRITY 등)
            • TIER: PR 티어
            • campaign_count: 캠페인 수
            • influencer_count: 인플루언서 수
            • total_impressions: 총 조회수 (IMP)
            • total_engagement: 총 인게이지먼트수 (ENG - 좋아요, 댓글, 공유 등)
            • avg_follower: 평균 팔로워 수
            • avg_engagement_rate: 기본 참여율 (ENG / IMP)
            • avg_engagement_rate_image: 이미지 효율성 (ENG / FOLLOWER) - 팔로워 대비 참여수
            • avg_engagement_rate_video: 영상 효율성 ((IMP + ENG) / FOLLOWER) - 팔로워 대비 노출수+참여수
            • oa_count: FNF 직접 PR 수행 캠페인 수 (OA=True)
            • retainer_count: 대행사를 통해 진행한 PR 캠페인 수 (OA=False)

            ⚠️ 중요: PR 컨텐츠 형식별 효율성 측정 기준
            - 이미지 컨텐츠 (Photo): 팔로워 수 대비 인게이지먼트수 (ENG / FOLLOWER)
            - 영상 컨텐츠 (Video): 팔로워 수 대비 (조회수 + 인게이지먼트수) ((IMP + ENG) / FOLLOWER)

            <분석 가이드라인>
            1. PR 방법별(BRAND AMBASSADOR, EXPOSURE-CELEBRITY 등) 효과성 비교 분석해줘
            2. 티어별 성과와 팔로워 규모의 상관관계를 분석해줘
            3. **컨텐츠 형식별 효율성 분석** (핵심):
               - 이미지 컨텐츠: avg_engagement_rate_image 값으로 팔로워 대비 인게이지먼트수 효율성 분석
               - 영상 컨텐츠: avg_engagement_rate_video 값으로 팔로워 대비 (조회수+인게이지먼트수) 효율성 분석  
               - Photo vs Video 형식별 최적 PR 방법과 티어 조합 제시
            4. FNF 직접 PR(OA=True) vs 대행사 PR(retainer, OA=False) 성과 차이와 활용 전략 분석해줘
            5. 참여율과 노출 효율성을 중심으로 PR 방법별 ROI 분석해줘
            6. 중국 PR 생태계의 특성과 KOL 활용 트렌드를 반영한 인사이트 제공해줘
            7. 각 PR 방법별 최적 활용 시나리오와 브랜드 목표별 매칭 전략 제시해줘
            8. 한 줄에 최대 100자, 최대 50줄까지 작성해줘
            9. 숫자는 절대로 변형하지 마라
            10. PR 방법별, 티어별 분석 후 빈줄 삽입해줘

            <데이터>
            {records}
            """
            
            # LLM 호출 후 저장
            response = ChinaMarketingAnalysisLLM.send_message_anthropic(prompt)
            file_name = '중국_PR_분석'
            ChinaMarketingAnalysisLLM.save_to_markdown(response, file_name)
            
            return response
        
        def pr_content_type_analysis(self):
            """PR 컨텐츠 형식별 효율성 분석 (이미지 vs 영상)"""
            print("📸 PR 컨텐츠 형식별 분석 시작...")
            
            # PR 컨텐츠 형식별 성과 데이터 조회
            df = self.sql_util.get_pr_content_type_analysis()
            if df is None:
                print("❌ PR 컨텐츠 형식별 데이터 조회 실패")
                return None
            
            records = df.to_dicts()
            
            # 테이블 스키마 컨텍스트 생성
            schema_context = TableSchemas.generate_analysis_context("CHN_MKT_PR")
            
            # LLM 분석 프롬프트
            prompt = f"""
            너는 PR 컨텐츠 효율성 전문 분석가야.
            밑에 전달하는 FNF의 PR 컨텐츠 형식별(Photo vs Video) 효율성 데이터를 바탕으로 분석해줘. response text는 Markdown형태로 작성해줘.

            {schema_context}

            📊 PR 컨텐츠 형식별 효율성 데이터:
            • METHOD: PR 방법 (BRAND AMBASSADOR, EXPOSURE-CELEBRITY 등)
            • TIER: PR 티어
            • content_format: 컨텐츠 형식 (Photo/Video)
            • CHANNEL: 채널 (Weibo, INS, Red 등)
            • campaign_count: 캠페인 수
            • influencer_count: 인플루언서 수
            • total_impressions: 총 노출수
            • total_engagement: 총 참여수
            • avg_follower: 평균 팔로워 수
            • photo_efficiency: Photo 효율성 (ENG / FOLLOWER) - 높을수록 효율적
            • video_efficiency: Video 효율성 ((IMP + ENG) / FOLLOWER) - 높을수록 효율적
            • basic_engagement_rate: 기본 참여율 (ENG / IMP)
            • oa_count: FNF 직접 PR 수
            • retainer_count: 대행사 PR 수

            ⚠️ 핵심 분석 포인트:
            - Photo: 팔로워 수 대비 참여수 효율성 중심
            - Video: 팔로워 수 대비 (노출수 + 참여수) 효율성 중심

            <분석 가이드라인>
            1. Photo vs Video 컨텐츠의 효율성 비교 (PR 방법별, 티어별, 채널별)
            2. 각 컨텐츠 형식에서 가장 효율적인 PR 방법과 채널 조합 식별
            3. 컨텐츠 형식별 최적 KOL 티어와 팔로워 규모 분석
            4. Weibo, INS, Red 등 채널별 컨텐츠 형식 적합성 분석
            5. FNF 직접 PR vs 대행사 PR(retainer)의 컨텐츠 형식별 효율성 차이
            6. PR 목적별(브랜드 인지도, 참여율 등) 컨텐츠 형식 전략 제시
            7. 한 줄에 최대 100자, 최대 40줄까지 작성해줘
            8. 숫자는 절대로 변형하지 마라

            <실제 데이터>
            {records}
            """
            
            # LLM 호출 후 저장
            response = ChinaMarketingAnalysisLLM.send_message_anthropic(prompt)
            file_name = 'PR_컨텐츠_형식별_효율성_분석'
            ChinaMarketingAnalysisLLM.save_to_markdown(response, file_name)
            
            return response
        
        def comprehensive_china_marketing_analysis(self):
            """중국 마케팅 종합 분석 (3개 분석 결과 통합)"""
            print("🎯 종합 분석 시작...")
            
            # 기존 분석 결과 파일들 읽기
            try:
                influencer_content = ChinaMarketingAnalysisLLM.get_markdown_file_content(
                    ChinaMarketingAnalysisLLM.OUTPUT_PATH_LLM_MD + '중국_인플루언서_분석.md'
                )
                media_content = ChinaMarketingAnalysisLLM.get_markdown_file_content(
                    ChinaMarketingAnalysisLLM.OUTPUT_PATH_LLM_MD + '중국_미디어_분석.md'
                )
                pr_content = ChinaMarketingAnalysisLLM.get_markdown_file_content(
                    ChinaMarketingAnalysisLLM.OUTPUT_PATH_LLM_MD + '중국_PR_분석.md'
                )
                
                # 종합 분석 콘텐츠 생성
                md_file_content = influencer_content + '\n\n' + media_content + '\n\n' + pr_content
                
            except FileNotFoundError as e:
                print(f"분석 파일을 찾을 수 없습니다: {e}")
                print("개별 분석을 먼저 실행해주세요.")
                return None
            
            # 플랫폼별 종합 데이터도 추가로 조회
            platform_df = self.sql_util.get_platform_comprehensive_analysis()
            platform_records = platform_df.to_dicts() if platform_df is not None else []
            
            # 전체 스키마 요약
            schemas_summary = TableSchemas.get_all_schemas_summary()
            
            # 종합 분석 프롬프트 (스키마 정보 포함)
            prompt = f"""
            너는 중국 마케팅 전략 수석 컨설턴트야.
            밑에 전달하는 FNF의 인플루언서, 미디어, PR 분석 결과와 플랫폼별 데이터를 종합해서 분석해줘.
            response text는 Markdown형태로 작성해줘.

            {schemas_summary}

            <분석 구조>
            1. 🎯 중국 마케팅 전체 성과 요약
            2. 📊 핵심 인사이트 및 발견사항
            3. 🔄 인플루언서-미디어-PR 간 시너지 분석
            4. 🏆 성공 요인 및 개선 영역 식별
            5. 📈 중국 시장 트렌드와의 연관성
            6. 💡 전략적 권장사항 및 액션 플랜
            7. 🔮 향후 전망 및 기회 요소

            <분석 가이드라인>
            - 도인(틱톡), 샤오홍슈, 위챗, 웨이보 등 플랫폼별 특성 반영
            - 인플루언서 티어별 최적 활용 전략 제시
            - 미디어 플랫폼별 예산 배분 최적화 방안
            - PR 방법별 브랜드 목표 매칭 전략
            - 중국 소비자 행동 패턴과 마케팅 생태계 트렌드 반영
            - 구체적이고 실행 가능한 권장사항 제시
            - 최대 80줄까지 작성 가능

            <플랫폼별 종합 데이터>
            {platform_records}

            <개별 분석 결과>
            {md_file_content}
            """
            
            # LLM 호출 후 저장
            response = ChinaMarketingAnalysisLLM.send_message_anthropic(prompt)
            file_name = os.getenv('OUTPUT_FILENAME', '중국 마케팅 캠페인 종합 분석.md').replace('.md', '')
            ChinaMarketingAnalysisLLM.save_to_markdown(response, file_name)
            
            print("✅ 중국 마케팅 캠페인 종합 분석 완료!")
            print(f"📁 출력 파일: {ChinaMarketingAnalysisLLM.OUTPUT_PATH_LLM_MD}{file_name}.md")
            
            return response


# 메인 실행부
if __name__ == '__main__':
    try:
        # 설정 검증
        print("🇨🇳 중국 마케팅 캠페인 AI 분석 시스템")
        print("=" * 60)
        
        # .env 파일에서 필수 환경변수 검증
        required_env_vars = [
            'ANTHROPIC_API_KEY',
            'SNOWFLAKE_ACCOUNT',
            'SNOWFLAKE_USER', 
            'SNOWFLAKE_PASSWORD',
            'SNOWFLAKE_DATABASE',
            'SNOWFLAKE_SCHEMA',
            'SNOWFLAKE_WAREHOUSE'
        ]
        
        missing_vars = [var for var in required_env_vars if not os.getenv(var)]
        if missing_vars:
            print(f"❌ 필수 환경변수가 설정되지 않았습니다: {missing_vars}")
            print("💡 .env 파일을 확인하고 필요한 환경변수를 설정하세요.")
            exit(1)
            
        print("✅ 환경변수 검증 완료")
        
        # 중국 마케팅 분석 인스턴스 생성 (연결 테스트 포함)
        try:
            worker = ChinaMarketingAnalysisLLM.ChinaMarketing()
        except ConnectionError as e:
            print(f"\n{e}")
            print("🛑 프로그램을 종료합니다.")
            exit(1)
        except Exception as e:
            print(f"❌ 시스템 초기화 실패: {e}")
            print("🛑 프로그램을 종료합니다.")
            exit(1)
        
        print("\n🚀 분석 시작!")
        print("=" * 60)
        
        # 개별 분석 실행
        print("1️⃣ 인플루언서 분석...")
        worker.influencer_analysis()
        
        print("\n2️⃣ 컨텐츠 형식별 효율성 분석...")
        worker.content_type_analysis()
        
        print("\n3️⃣ 미디어 분석...")
        worker.media_analysis()
        
        print("\n4️⃣ PR 분석...")
        worker.pr_analysis()
        
        print("\n5️⃣ PR 컨텐츠 형식별 효율성 분석...")
        worker.pr_content_type_analysis()
        
        # 종합 분석 실행
        print("\n6️⃣ 종합 분석...")
        worker.comprehensive_china_marketing_analysis()
        
        print("\n" + "=" * 60)
        print("🎉 모든 분석이 완료되었습니다!")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ 사용자에 의해 중단되었습니다.")
        exit(0)
    except Exception as e:
        print(f"\n❌ 예상치 못한 오류 발생: {e}")
        print("🛑 프로그램을 종료합니다.")
        exit(1)

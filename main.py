"""
중국 마케팅 캠페인 분석 시스템 메인 실행 스크립트
"""

import argparse
import sys
import os
from analysis.china_marketing_analysis import ChinaMarketingAnalysisLLM
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()


def parse_arguments():
    """명령행 인수 파싱"""
    parser = argparse.ArgumentParser(
        description='중국 마케팅 캠페인 AI 자동 분석 시스템',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
사용 예시:
  python main.py                               # 전체 분석 (인플루언서 → 미디어 → PR → 종합)
  python main.py --analysis-type influencer   # 인플루언서 분석만 실행
  python main.py --analysis-type media        # 미디어 분석만 실행
  python main.py --analysis-type pr           # PR 분석만 실행
  python main.py --analysis-type comprehensive # 종합 분석만 실행
        """
    )
    
    parser.add_argument(
        '--analysis-type',
        type=str,
        choices=['influencer', 'media', 'pr', 'comprehensive', 'all'],
        default='all',
        help='분석 유형 선택: influencer(인플루언서), media(미디어), pr(PR), comprehensive(종합), all(전체) - 기본값: all'
    )
    
    return parser.parse_args()


def run_analysis(analysis_type: str):
    """분석 실행"""
    try:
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
            return False
        
        # 중국 마케팅 분석 인스턴스 생성 (연결 테스트 포함)
        try:
            analyzer = ChinaMarketingAnalysisLLM.ChinaMarketing()
        except ConnectionError as e:
            print(f"\n{e}")
            return False
        except Exception as e:
            print(f"❌ 시스템 초기화 실패: {e}")
            return False
        
        print(f"\n🎯 분석 유형: {analysis_type}")
        print("=" * 50)
        
        if analysis_type == 'influencer':
            print("🎭 인플루언서 분석 실행...")
            analyzer.influencer_analysis()
            
        elif analysis_type == 'media':
            print("📺 미디어 분석 실행...")
            analyzer.media_analysis()
            
        elif analysis_type == 'pr':
            print("📢 PR 분석 실행...")
            analyzer.pr_analysis()
            
        elif analysis_type == 'comprehensive':
            print("🎯 종합 분석 실행...")
            analyzer.comprehensive_china_marketing_analysis()
            
        elif analysis_type == 'all':
            print("🇨🇳 전체 중국 마케팅 분석 실행...")
            print("=" * 50)
            
            print("1️⃣ 인플루언서 분석...")
            analyzer.influencer_analysis()
            
            print("2️⃣ 미디어 분석...")
            analyzer.media_analysis()
            
            print("3️⃣ PR 분석...")
            analyzer.pr_analysis()
            
            print("4️⃣ 종합 분석...")
            analyzer.comprehensive_china_marketing_analysis()
        
        return True
        
    except Exception as e:
        print(f"❌ 분석 실행 오류: {e}")
        return False


def main():
    """메인 함수"""
    print("=" * 60)
    print("🇨🇳 중국 마케팅 캠페인 AI 자동 분석 시스템")
    print("=" * 60)
    
    # 명령행 인수 파싱
    args = parse_arguments()
    
    try:
        # 분석 실행
        success = run_analysis(args.analysis_type)
        
        if success:
            print("\n" + "=" * 60)
            print("✅ 분석 완료!")
            print(f"📁 출력 디렉토리: {ChinaMarketingAnalysisLLM.OUTPUT_PATH_LLM_MD}")
            print(f"📄 출력 파일: {os.getenv('OUTPUT_FILENAME', '중국 마케팅 캠페인 종합 분석.md')}")
            print("=" * 60)
        else:
            print("\n" + "=" * 60)
            print("❌ 분석 실패")
            print("=" * 60)
            sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n분석이 중단되었습니다.")
        sys.exit(0)
    
    except Exception as e:
        print(f"\n예상치 못한 오류가 발생했습니다: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
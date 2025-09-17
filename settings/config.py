"""
중국 마케팅 캠페인 분석 시스템 설정 파일
"""

import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()


class Config:
    """마케팅 분석 시스템 설정 클래스"""
    
    # 프로젝트 경로
    ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # OpenAI API 설정
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL_VERSION = os.getenv('OPENAI_MODEL_VERSION', 'gpt-4-turbo-preview')
    MAX_TOKENS = int(os.getenv('MAX_TOKENS', '4000'))
    TEMPERATURE = float(os.getenv('TEMPERATURE', '0.7'))
    
    # Claude API 설정 (sales_analysis.py 호환성)
    CLAUDE_API_KEY = os.getenv('CLAUDE_API_KEY')
    CLAUDE_MODEL_VERSION = os.getenv('CLAUDE_MODEL_VERSION', 'claude-3-sonnet-20240229')
    
    # 출력 설정
    OUTPUT_DIRECTORY = os.getenv('OUTPUT_DIRECTORY', 'output')
    OUTPUT_FILENAME = os.getenv('OUTPUT_FILENAME', '중국 마케팅 캠페인 종합 분석.md')
    
    # Snowflake 설정
    SNOWFLAKE_ACCOUNT = os.getenv('SNOWFLAKE_ACCOUNT')
    SNOWFLAKE_USER = os.getenv('SNOWFLAKE_USER')
    SNOWFLAKE_PASSWORD = os.getenv('SNOWFLAKE_PASSWORD')
    SNOWFLAKE_DATABASE = os.getenv('SNOWFLAKE_DATABASE')
    SNOWFLAKE_SCHEMA = os.getenv('SNOWFLAKE_SCHEMA')
    SNOWFLAKE_WAREHOUSE = os.getenv('SNOWFLAKE_WAREHOUSE')
    
    @classmethod
    def validate(cls):
        """설정값 유효성 검사"""
        if not cls.OPENAI_API_KEY:
            raise ValueError("OpenAI API 키가 설정되지 않았습니다. .env 파일에 OPENAI_API_KEY를 설정하세요.")
        
        # Snowflake 설정 검증
        snowflake_required = [
            cls.SNOWFLAKE_ACCOUNT,
            cls.SNOWFLAKE_USER,
            cls.SNOWFLAKE_PASSWORD,
            cls.SNOWFLAKE_DATABASE,
            cls.SNOWFLAKE_SCHEMA,
            cls.SNOWFLAKE_WAREHOUSE
        ]
        
        if not all(snowflake_required):
            raise ValueError("Snowflake 연결 정보가 불완전합니다. .env 파일에 SNOWFLAKE_* 설정을 확인하세요.")
        
        return True

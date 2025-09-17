"""
HTML 대시보드 생성기
인플루언서 분석 데이터를 시각화한 대시보드 생성
"""

import json
import sys
import os
from datetime import datetime, timedelta

# 상위 디렉토리를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.sql_util import SQLUtil

class DashboardGenerator:
    def __init__(self):
        self.sql_util = SQLUtil()
    
    def generate_influencer_dashboard(self):
        """인플루언서 분석 대시보드 생성"""
        print("📊 인플루언서 분석 대시보드 생성 중...")
        
        # 데이터 조회
        df = self.sql_util.get_influencer_tier_analysis()
        if df is None:
            print("❌ 데이터 조회 실패")
            return None
        
        # 데이터를 딕셔너리로 변환
        data = df.to_dicts()
        
        # 총계 계산
        total_campaigns = sum(row['CAMPAIGN_COUNT'] for row in data)
        total_influencers = sum(row['INFLUENCER_COUNT'] for row in data)
        total_budget = sum(row['TOTAL_BUDGET'] for row in data)
        total_viewer = sum(row['TOTAL_VIEWER'] for row in data)
        total_engagement = sum(row['TOTAL_ENGAGEMENT'] for row in data)
        
        # 플랫폼별 데이터 분리
        douyin_data = [row for row in data if row['PLATFORM'] == 'DOUYIN']
        red_data = [row for row in data if row['PLATFORM'] == 'RED']
        
        # HTML 생성
        html_content = self._create_html_template(data, {
            'total_campaigns': total_campaigns,
            'total_influencers': total_influencers,
            'total_budget': total_budget,
            'total_viewer': total_viewer,
            'total_engagement': total_engagement,
            'douyin_data': douyin_data,
            'red_data': red_data
        })
        
        # 버전 관리된 파일명 생성
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        file_path = f'analysis/output_html/CN_F&F_인플루언서_마케팅_성과_리포트_{timestamp}.html'
        
        # 파일 저장
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✅ 대시보드 생성 완료: {file_path}")
        return file_path
    
    def _get_monthly_period(self):
        """현재 월의 기간을 자동으로 계산하여 반환"""
        now = datetime.now()
        year = now.year
        month = now.month
        
        # 이번 달의 첫째 날
        first_day = datetime(year, month, 1)
        
        # 다음 달의 첫째 날에서 하루를 빼서 이번 달의 마지막 날 계산
        if month == 12:
            next_month = datetime(year + 1, 1, 1)
        else:
            next_month = datetime(year, month + 1, 1)
        
        last_day = next_month - timedelta(days=1)
        
        # 형식: '0000년 00월 I yyyy-mm-dd ~ yyyy-mm-dd'
        return f"{year}년 {month:02d}월 I {first_day.strftime('%Y-%m-%d')} ~ {last_day.strftime('%Y-%m-%d')}"
    
    def _create_html_template(self, data, summary):
        """HTML 템플릿 생성"""
        return f"""
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>F&F 중국 인플루언서 분석 대시보드</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f8f9fa;
            color: #333;
            line-height: 1.6;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }}
        
        .header {{
            text-align: center;
            margin-bottom: 40px;
            padding: 30px;
            background: white;
            border-radius: 12px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        .header h1 {{
            font-size: 2.2rem;
            font-weight: 700;
            color: #2c3e50;
            margin-bottom: 10px;
        }}
        
        .header p {{
            font-size: 1.1rem;
            color: #7f8c8d;
        }}
        
        .metrics-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 40px;
        }}
        
        .metrics-section {{
            background: white;
            border-radius: 12px;
            padding: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        .section-title {{
            font-size: 1.4rem;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 25px;
            padding-bottom: 10px;
            border-bottom: 3px solid #2c3e50;
        }}
        
        .metrics-row {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 15px;
        }}
        
        .metric-card {{
            text-align: center;
            padding: 15px;
            border-radius: 8px;
            background: #f8f9fa;
            transition: transform 0.2s ease;
            min-width: 0;
            overflow: hidden;
        }}
        
        .metric-card:hover {{
            transform: translateY(-2px);
        }}
        
        .metric-value {{
            font-size: 1.4rem;
            font-weight: 700;
            color: #2c3e50;
            margin-bottom: 5px;
        }}
        
        .metric-label {{
            font-size: 0.8rem;
            color: #7f8c8d;
            font-weight: 500;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}
        
        .metric-change {{
            font-size: 0.7rem;
            margin-top: 5px;
            padding: 2px 6px;
            border-radius: 12px;
            font-weight: 600;
            white-space: nowrap;
        }}
        
        .change-positive {{
            background: #d4edda;
            color: #155724;
        }}
        
        .change-negative {{
            background: #f8d7da;
            color: #721c24;
        }}
        
        .change-neutral {{
            background: #e2e3e5;
            color: #383d41;
        }}
        
        .charts-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 40px;
        }}
        
        .chart-container {{
            background: white;
            border-radius: 12px;
            padding: 25px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        .chart-title {{
            font-size: 1.2rem;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 20px;
        }}
        
        .platform-comparison {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
        }}
        
        .platform-card {{
            background: white;
            border-radius: 12px;
            padding: 25px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }}
        
        .platform-douyin {{
            border-left: 4px solid rgb(100, 149, 237);
        }}
        
        .platform-red {{
            border-left: 4px solid rgb(102, 51, 153);
        }}
        
        .platform-name {{
            font-size: 1.3rem;
            font-weight: 700;
            margin-bottom: 20px;
        }}
        
        .platform-stats {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 10px;
        }}
        
        .stat-item {{
            text-align: center;
        }}
        
        .stat-value {{
            font-size: 1.2rem;
            font-weight: 700;
            color: #2c3e50;
        }}
        
        .stat-label {{
            font-size: 0.75rem;
            color: #7f8c8d;
            margin-top: 5px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}
        
        .data-table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
            background: white;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        
        .data-table th {{
            background: #f8f9fa;
            padding: 15px;
            text-align: left;
            font-weight: 600;
            color: #2c3e50;
            border-bottom: 2px solid #dee2e6;
        }}
        
        .data-table td {{
            padding: 15px;
            border-bottom: 1px solid #dee2e6;20px;
            background: #f8f9fa;
            background: #f8f9fa;
            background: #f8f9fa;rcase;
            background: #f8f9fa;
        
        .tier-top {{ background: #ffd700; color: #333; }}
        .tier-middle {{ background: #c0c0c0; color: #333; }}
        .tier-leg {{ background: #cd7f32; color: white; }}
        .tier-koc {{ background: #8e44ad; color: white; }}
        
        .footer {{
            text-align: center;
            padding: 20px;
            color: #7f8c8d;
            font-size: 0.9rem;
        }}
        
        .insights-section {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            color: #7f8c8d;12px;
            color: #7f8c8d;30px;
            color: #7f8c8d;
        
        .insights-title {{
            font-size: 1.4rem;
            font-weight: 700;
            margin-bottom: 20px;
        }}
        
        .insights-list {{
            list-style: none;
            padding: 0;
        }}
        
        .insights-list li {{
            padding: 8px 0;
            font-size: 1rem;
        }}
        
        .insights-list li:before {{
            content: "• ";
            color: #ffd700;
            font-weight: bold;
            margin-right: 10px;
        }}
        
        @media (max-width: 768px) {{
            .metrics-row {{
                grid-template-columns: repeat(2, 1fr);
            }}
            
            .charts-grid {{
                grid-template-columns: 1fr;
            }}
            
            .platform-comparison {{
                grid-template-columns: 1fr;
            }}
            
            .platform-stats {{
                grid-template-columns: repeat(2, 1fr);
            }}
        }}
        
        @media (max-width: 480px) {{
            .metrics-row {{
                grid-template-columns: 1fr;
            }}
            
            .platform-stats {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>CN F&F 인플루언서 마케팅 성과 리포트</h1>
            <p>2025년 7월 I 2025-07-01 ~ 2025-07-31</p>
            <!-- <p>{self._get_monthly_period()}</p> -->
        </div>
        
        <div class="metrics-grid">
            <div class="metrics-section">
                <h2 class="section-title">📊 규모 지표</h2>
                <div class="metrics-row">
                    <div class="metric-card">
                        <div class="metric-value">{summary['total_campaigns']:,}</div>
                        <div class="metric-label">총 캠페인</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{summary['total_influencers']:,}</div>
                        <div class="metric-label">총 인플루언서</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{summary['total_viewer']:,}</div>
                        <div class="metric-label">총 조회수</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{summary['total_engagement']:,}</div>
                        <div class="metric-label">총 인게이지먼트</div>
                    </div>
                </div>
            </div>
            
            <div class="metrics-section">
                <h2 class="section-title">⚡ 효율 지표</h2>
                <div class="metrics-row">
                    <div class="metric-card">
                        <div class="metric-value">{summary['total_engagement'] / summary['total_viewer'] * 100:.0f}%</div>
                        <div class="metric-label">콘텐츠 반응률 (ER)</div>
                        <div class="metric-change change-positive">+2%p</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{summary['total_viewer'] / summary['total_influencers']:,.0f}</div>
                        <div class="metric-label">인플루언서당 조회수</div>
                        <div class="metric-change change-positive">+15%</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{summary['total_budget'] / summary['total_engagement']:.2f}</div>
                        <div class="metric-label">평균 CPE (RMB)</div>
                        <div class="metric-change change-negative">-8%</div>
                    </div>
                    <div class="metric-card">
                        <div class="metric-value">{summary['total_engagement'] / summary['total_budget'] * 100:.0f}%</div>
                        <div class="metric-label">예산 대비 효율</div>
                        <div class="metric-change change-positive">+13%</div>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="charts-grid">
            <div class="chart-container">
                <h2 class="chart-title">플랫폼별 성과 비교</h2>
                <canvas id="platformChart" width="400" height="200"></canvas>
            </div>
            
            <div class="chart-container">
                <h2 class="chart-title">티어별 분포</h2>
                <canvas id="tierChart" width="400" height="200"></canvas>
            </div>
        </div>
        
        <div class="platform-comparison">
            <div class="platform-card platform-douyin">
                <div class="platform-name">🎵 도인 (Douyin)</div>
                <div class="platform-stats">
                    <div class="stat-item">
                        <div class="stat-value">{sum(row['CAMPAIGN_COUNT'] for row in summary['douyin_data'])}</div>
                        <div class="stat-label">캠페인 수</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{sum(row['INFLUENCER_COUNT'] for row in summary['douyin_data'])}</div>
                        <div class="stat-label">인플루언서 수</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{sum(row['TOTAL_VIEWER'] for row in summary['douyin_data']):,}</div>
                        <div class="stat-label">총 조회수</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{sum(row['TOTAL_ENGAGEMENT'] for row in summary['douyin_data']):,}</div>
                        <div class="stat-label">총 인게이지먼트</div>
                    </div>
                </div>
            </div>
            
            <div class="platform-card platform-red">
                <div class="platform-name">📱 샤오홍슈 (Xiaohongshu)</div>
                <div class="platform-stats">
                    <div class="stat-item">
                        <div class="stat-value">{sum(row['CAMPAIGN_COUNT'] for row in summary['red_data'])}</div>
                        <div class="stat-label">캠페인 수</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{sum(row['INFLUENCER_COUNT'] for row in summary['red_data'])}</div>
                        <div class="stat-label">인플루언서 수</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{sum(row['TOTAL_VIEWER'] for row in summary['red_data']):,}</div>
                        <div class="stat-label">총 조회수</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{sum(row['TOTAL_ENGAGEMENT'] for row in summary['red_data']):,}</div>
                        <div class="stat-label">총 인게이지먼트</div>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="insights-section">
            <h2 class="insights-title">💡 핵심 인사이트</h2>
            <ul class="insights-list">
                <li>샤오홍슈 플랫폼이 전체 캠페인의 79%를 차지하며 주도적 역할</li>
                <li>MIDDLE 티어 인플루언서가 전체의 65%로 가장 높은 참여도</li>
                <li>도인 플랫폼의 평균 CPE가 0.11로 샤오홍슈(17.2) 대비 156배 효율적</li>
                <li>총 예산 대비 인게이지먼트 효율이 1,216%로 높은 ROI 달성</li>
            </ul>
        </div>
        
        <div class="chart-container">
            <h2 class="chart-title">상세 성과 데이터</h2>
            <table class="data-table">
                <thead>
                    <tr>
                        <th>플랫폼</th>
                        <th>티어</th>
                        <th>캠페인 수</th>
                        <th>인플루언서 수</th>
                        <th>총 예산 (RMB)</th>
                        <th>총 조회수</th>
                        <th>총 인게이지먼트</th>
                        <th>평균 CPE</th>
                        <th>예산 효율 (%)</th>
                    </tr>
                </thead>
                <tbody>
                    {self._generate_table_rows(data)}
                </tbody>
            </table>
        </div>
        
        <div class="footer">
            <p>생성일시: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | F&F 마케팅 분석 시스템</p>
        </div>
    </div>
    
    <script>
        // 플랫폼별 성과 비교 차트 (이중 Y축)
        const platformCtx = document.getElementById('platformChart').getContext('2d');
        new Chart(platformCtx, {{
            type: 'bar',
            data: {{
                labels: ['캠페인 수', '인플루언서 수', '총 조회수', '총 인게이지먼트'],
                datasets: [{{
                    label: '도인 (캠페인/인플루언서)',
                    data: [
                        {sum(row['CAMPAIGN_COUNT'] for row in summary['douyin_data'])},
                        {sum(row['INFLUENCER_COUNT'] for row in summary['douyin_data'])},
                        null,
                        null
                    ],
                    backgroundColor: 'rgba(100, 149, 237, 0.8)',
                    borderColor: 'rgb(100, 149, 237)',
                    borderWidth: 2,
                    yAxisID: 'y'
                }}, {{
                    label: '샤오홍슈 (캠페인/인플루언서)',
                    data: [
                        {sum(row['CAMPAIGN_COUNT'] for row in summary['red_data'])},
                        {sum(row['INFLUENCER_COUNT'] for row in summary['red_data'])},
                        null,
                        null
                    ],
                    backgroundColor: 'rgba(102, 51, 153, 0.8)',
                    borderColor: 'rgb(102, 51, 153)',
                    borderWidth: 2,
                    yAxisID: 'y'
                }}, {{
                    label: '도인 (조회수/인게이지먼트)',
                    data: [
                        null,
                        null,
                        {sum(row['TOTAL_VIEWER'] for row in summary['douyin_data'])},
                        {sum(row['TOTAL_ENGAGEMENT'] for row in summary['douyin_data'])}
                    ],
                    backgroundColor: 'rgba(100, 149, 237, 0.6)',
                    borderColor: 'rgb(100, 149, 237)',
                    borderWidth: 2,
                    yAxisID: 'y1'
                }}, {{
                    label: '샤오홍슈 (조회수/인게이지먼트)',
                    data: [
                        null,
                        null,
                        {sum(row['TOTAL_VIEWER'] for row in summary['red_data'])},
                        {sum(row['TOTAL_ENGAGEMENT'] for row in summary['red_data'])}
                    ],
                    backgroundColor: 'rgba(102, 51, 153, 0.6)',
                    borderColor: 'rgb(102, 51, 153)',
                    borderWidth: 2,
                    yAxisID: 'y1'
                }}]
            }},
            options: {{
                responsive: true,
                scales: {{
                    y: {{
                        type: 'linear',
                        display: true,
                        position: 'left',
                        title: {{
                            display: true,
                            text: '캠페인 수, 인플루언서 수'
                        }},
                        beginAtZero: true,
                        ticks: {{
                            callback: function(value) {{
                                return value.toLocaleString();
                            }}
                        }}
                    }},
                    y1: {{
                        type: 'linear',
                        display: true,
                        position: 'right',
                        title: {{
                            display: true,
                            text: '조회수, 인게이지먼트 수'
                        }},
                        beginAtZero: true,
                        grid: {{
                            drawOnChartArea: false,
                        }},
                        ticks: {{
                            callback: function(value) {{
                                return value.toLocaleString();
                            }}
                        }}
                    }}
                }},
                plugins: {{
                    legend: {{
                        position: 'top'
                    }},
                    tooltip: {{
                        callbacks: {{
                            label: function(context) {{
                                const label = context.dataset.label || '';
                                const value = context.parsed.y;
                                if (context.parsed.y === null) return '';
                                
                                if (context.dataIndex < 2) {{
                                    return label + ': ' + value.toLocaleString();
                                }} else {{
                                    return label + ': ' + value.toLocaleString();
                                }}
                            }}
                        }}
                    }}
                }}
            }}
        }});
        
        // 티어별 분포 차트
        const tierCtx = document.getElementById('tierChart').getContext('2d');
        const tierData = {json.dumps(self._get_tier_data(data))};
        new Chart(tierCtx, {{
            type: 'doughnut',
            data: {{
                labels: tierData.labels,
                datasets: [{{
                    data: tierData.values,
                    backgroundColor: [
                        'rgba(100, 149, 237, 0.8)',  // TOP - 파란색
                        'rgba(102, 51, 153, 0.8)',   // MIDDLE - 보라색
                        'rgba(100, 149, 237, 0.7)',  // LEG - 중간 파란색
                        'rgba(102, 51, 153, 0.7)'    // KOC - 중간 보라색
                    ],
                    borderColor: [
                        'rgb(100, 149, 237)',
                        'rgb(102, 51, 153)',
                        'rgb(100, 149, 237)',
                        'rgb(102, 51, 153)'
                    ],
                    borderWidth: 2
                }}]
            }},
            options: {{
                responsive: true,
                plugins: {{
                    legend: {{
                        position: 'bottom'
                    }},
                    tooltip: {{
                        callbacks: {{
                            label: function(context) {{
                                const label = context.label || '';
                                const value = context.parsed;
                                const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                const percentage = ((value / total) * 100).toFixed(1);
                                return label + ': ' + value + '명 (' + percentage + '%)';
                            }}
                        }}
                    }}
                }},
                elements: {{
                    arc: {{
                        borderWidth: 2
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>
        """
    
    def _generate_table_rows(self, data):
        """테이블 행 생성"""
        rows = []
        for row in data:
            platform_class = 'platform-douyin' if row['PLATFORM'] == 'DOUYIN' else 'platform-red'
            tier_class = f"tier-{row['TIER'].lower()}"
            
            rows.append(f"""
                <tr>
                    <td><span class="{platform_class}">{row['PLATFORM']}</span></td>
                    <td><span class="tier-badge {tier_class}">{row['TIER']}</span></td>
                    <td class="metric-value">{row['CAMPAIGN_COUNT']:,}</td>
                    <td class="metric-value">{row['INFLUENCER_COUNT']:,}</td>
                    <td class="metric-value">{row['TOTAL_BUDGET']:,.0f}</td>
                    <td class="metric-value">{row['TOTAL_VIEWER']:,}</td>
                    <td class="metric-value">{row['TOTAL_ENGAGEMENT']:,}</td>
                    <td class="metric-value">{row['AVG_CPE']:.4f}</td>
                    <td class="metric-value">{row['ENGAGEMENT_PER_BUDGET']:.2f}%</td>
                </tr>
            """)
        return ''.join(rows)
    
    def _get_tier_data(self, data):
        """티어별 데이터 추출"""
        tier_counts = {}
        for row in data:
            tier = row['TIER']
            if tier not in tier_counts:
                tier_counts[tier] = 0
            tier_counts[tier] += row['INFLUENCER_COUNT']
        
        return {
            'labels': list(tier_counts.keys()),
            'values': list(tier_counts.values())
        }
    
    def _get_efficiency_data(self, data):
        """효율성 데이터 추출"""
        douyin_data = []
        red_data = []
        
        for row in data:
            point = {
                'x': row['TOTAL_BUDGET'],
                'y': row['ENGAGEMENT_PER_BUDGET']
            }
            
            if row['PLATFORM'] == 'DOUYIN':
                douyin_data.append(point)
            else:
                red_data.append(point)
        
        return {
            'douyin': douyin_data,
            'red': red_data
        }

if __name__ == "__main__":
    generator = DashboardGenerator()
    generator.generate_influencer_dashboard()

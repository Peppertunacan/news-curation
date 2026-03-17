from io import BytesIO
from reportlab.lib.utils import ImageReader 
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, explode, count, from_json
from pyspark.sql.types import ArrayType, StringType, StructType, StructField, TimestampType
from wordcloud import WordCloud
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from hdfs import InsecureClient

# 데이터 카테고리 통계 계산
def get_category_stats(raw_data_df):
    category_count = raw_data_df.groupBy("category").count().collect()
    return [{'category': row['category'], 'article_count': row['count']} for row in category_count]

# 키워드 트렌드 추출
def extract_keyword_trend(raw_data_df):
    # 키워드를 explode하고 카운트하기
    keywords_df = raw_data_df.withColumn("keywords", explode(col("keywords")))
    keyword_count = keywords_df.groupBy("keywords").count().collect()
    return [{'keyword': row['keywords'], 'count': row['count']} for row in keyword_count]

# 카테고리 통계 차트 생성
def create_category_chart(category_stats, output_path, font_prop):
    categories = [c['category'] for c in category_stats]
    counts = [c['article_count'] for c in category_stats]
    
    data = list(zip(categories, counts))
    classified = [item for item in data if item[0] != '미분류']
    unclassified = [item for item in data if item[0] == '미분류']
    
    classified_sorted = sorted(classified, key=lambda x: x[1], reverse=True)
    final_data = classified_sorted + unclassified
    
    sorted_categories, sorted_counts = zip(*final_data)
    
    plt.figure(figsize=(10, 6))
    plt.bar(sorted_categories, sorted_counts, color='skyblue')
    plt.xlabel('Category', fontproperties=font_prop)
    plt.ylabel('Article Count', fontproperties=font_prop)
    plt.title('Category Statistics', fontproperties=font_prop)
    plt.xticks(rotation=45, ha='right', fontproperties=font_prop)
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()

# 키워드 워드클라우드 생성
def create_wordcloud(keyword_trend, output_path, font_path):
    word_freq = {k['keyword']: k['count'] for k in keyword_trend}
    wc = WordCloud(font_path=font_path, width=800, height=600, background_color='white')
    wc.generate_from_frequencies(word_freq)
    wc.to_file(output_path)

# PDF 리포트 생성
# PDF 리포트 생성 함수 수정
def create_report(report_data_df, output_pdf_path, font_path, date, hdfs_client):  # hdfs_client 인자 추가
    font_prop = fm.FontProperties(fname=font_path)
    
    # 메모리 버퍼 생성
    category_buffer = BytesIO()
    wordcloud_buffer = BytesIO()
    
    # 카테고리 통계 및 키워드 트렌드 생성
    category_stats = get_category_stats(report_data_df)
    keyword_trend = extract_keyword_trend(report_data_df)

    # 1. 카테고리 차트를 메모리에 저장
    categories = [c['category'] for c in category_stats]
    counts = [c['article_count'] for c in category_stats]
    
    plt.figure(figsize=(10, 6))
    plt.bar(categories, counts, color='skyblue')
    plt.xlabel('Category', fontproperties=font_prop)
    plt.ylabel('Article Count', fontproperties=font_prop)
    plt.title('Category Statistics', fontproperties=font_prop)
    plt.xticks(rotation=45, ha='right', fontproperties=font_prop)
    plt.tight_layout()
    plt.savefig(category_buffer, format='png')
    plt.close()
    category_buffer.seek(0)

    # 2. 워드클라우드를 메모리에 저장
    word_freq = {k['keyword']: k['count'] for k in keyword_trend}
    wc = WordCloud(font_path=font_path, width=800, height=600, background_color='white')
    wc.generate_from_frequencies(word_freq)
    wc.to_image().save(wordcloud_buffer, format='PNG')
    wordcloud_buffer.seek(0)

    # 3. PDF를 메모리에 생성
    pdf_buffer = BytesIO()
    c = canvas.Canvas(pdf_buffer, pagesize=A4)
    width, height = A4
    pdfmetrics.registerFont(TTFont('NotoSansKR', font_path))
    
    # PDF 내용 작성
    c.setFont('NotoSansKR', 18)
    y = height - 50
    c.drawString(50, y, f"News Report for {date}")
    
    # 차트 추가
    y -= 50
    c.setFont('NotoSansKR', 14)
    c.drawString(50, y, "Category Statistics:")
    c.drawImage(ImageReader(category_buffer), 50, y-300, width=500, height=300)
    
    # 워드클라우드 추가
    y -= 320
    c.drawString(50, y, "Top Keywords (Word Cloud):")
    c.drawImage(ImageReader(wordcloud_buffer), 50, y-300, width=500, height=300)
    
    c.save()
    pdf_buffer.seek(0)

    # 4. HDFS에 직접 업로드
    hdfs_client.write(output_pdf_path, pdf_buffer.getvalue(), overwrite=True)
    
    # 버퍼 정리
    category_buffer.close()
    wordcloud_buffer.close()
    pdf_buffer.close()

def main(report_date_str):
    # 스파크 세션 생성
    spark = SparkSession.builder \
            .appName("DailyNewsReport") \
            .getOrCreate()
            

    # 경로 설정
    namenode_url = "http://namenode:9870/"
    hdfs_path = "/user/news_archive"
    input_path = f"{hdfs_path}/json/{report_date_str}.jsonl"
    output_pdf_path = f"{hdfs_path}/pdf/{report_date_str}.pdf"
    font_path = '/usr/share/fonts/truetype/nanum/NanumGothic.ttf'
    
    # HDFS 클라이언트 생성
    hdfs_client = InsecureClient(namenode_url, user='hadoop')
    
    if hdfs_client.status(input_path, strict=False):
        print(f"[HDFS 파일 존재] {input_path}")
    else:
        print(f"[HDFS 파일 없음] {input_path}")
        return

    # JSONL 파일 로딩
    print(f"Loading data from {input_path}")
    # 스파크 데이터프레임으로 읽기
    temp_url = f"hdfs://namenode:8020/{input_path}"
    
    schema = StructType([
        StructField("write_date", TimestampType(), True),
        StructField("category", StringType(), True),
        StructField("keywords", ArrayType(StringType()), True),
    ])
    
    
    raw_data_df = spark.read.schema(schema) \
        .json(temp_url) \

    # 리포트 생성
    create_report(raw_data_df, output_pdf_path, font_path, report_date_str, hdfs_client)

if __name__ == "__main__":
    # 날짜 인자 받기
    report_date = "2025-05-27"
    
    # 하루 전 날짜로 설정
    # report_date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')

    print(f"Generating report for date: {report_date}")
    main(report_date)

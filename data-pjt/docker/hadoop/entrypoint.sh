#!/bin/bash

# 볼륨 디렉토리 권한 설정
echo "Setting up volume permissions..."
mkdir -p /tmp/hadoop-root/dfs/name
chown hadoop:hadoop /tmp/hadoop-root/dfs/name
chmod 755 /tmp/hadoop-root/dfs/name

# namenode format (필요한 경우에만)
if [ ! -d "/tmp/hadoop-root/dfs/name/current" ]; then
    echo "Formatting namenode..."
    hdfs namenode -format -force
fi

# namenode 백그라운드에서 시작
echo "Starting namenode..."
hdfs namenode &
NAMENODE_PID=$!

# 안전 모드 해제 대기 (핵심 수정 부분)
echo "안전 모드 해제 대기..."
hdfs dfsadmin -safemode wait

# HDFS 디렉토리 및 권한 설정
echo "Setting up HDFS directories..."
hdfs dfs -mkdir -p /user 2>/dev/null || true
hdfs dfs -chmod 755 /user 2>/dev/null || true
hdfs dfs -chown hadoop:supergroup /user 2>/dev/null || true
hdfs dfs -mkdir -p /user/news_archive 2>/dev/null || true
hdfs dfs -mkdir -p /user/news_archive/json 2>/dev/null || true
hdfs dfs -mkdir -p /user/news_archive/pdf 2>/dev/null || true
hdfs dfs -mkdir -p /user/airflow 2>/dev/null || true
hdfs dfs -chmod 755 /user/news_archive 2>/dev/null || true
hdfs dfs -chmod 755 /user/news_archive/json 2>/dev/null || true
hdfs dfs -chmod 755 /user/news_archive/pdf 2>/dev/null || true
hdfs dfs -chmod 755 /user/airflow 2>/dev/null || true
hdfs dfs -chown hadoop:supergroup /user/news_archive 2>/dev/null || true
hdfs dfs -chown hadoop:supergroup /user/news_archive/json 2>/dev/null || true
hdfs dfs -chown hadoop:supergroup /user/news_archive/pdf 2>/dev/null || true
hdfs dfs -chown airflow:airflow /user/airflow 2>/dev/null || true

echo "HDFS setup completed!"

# namenode 프로세스를 포그라운드로 유지
wait $NAMENODE_PID
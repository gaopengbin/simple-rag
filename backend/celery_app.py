from celery import Celery
import logging
import os

logger = logging.getLogger(__name__)

# Redis地址（支持环境变量，Docker中使用服务名 redis）
REDIS_HOST = os.environ.get('REDIS_HOST', '127.0.0.1')
REDIS_PORT = os.environ.get('REDIS_PORT', '6379')

# Celery配置
celery_app = Celery(
    'simple_rag',
    broker=f'redis://{REDIS_HOST}:{REDIS_PORT}/0',      # 消息队列
    backend=f'redis://{REDIS_HOST}:{REDIS_PORT}/1',     # 结果存储
    include=['tasks']                                    # 自动导入任务模块
)

# Celery配置
celery_app.conf.update(
    # 序列化
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='Asia/Shanghai',
    enable_utc=True,
    
    # 任务配置
    task_acks_late=True,                    # Worker崩溃时任务不丢失
    task_reject_on_worker_lost=True,
    task_time_limit=300,                    # 5分钟超时
    task_soft_time_limit=240,               # 4分钟软超时
    
    # 重试配置
    task_default_retry_delay=10,            # 重试间隔10秒
    task_max_retries=3,                     # 最多重试3次
    
    # 并发配置
    worker_prefetch_multiplier=1,           # 预取1个任务（减少等待）
    worker_max_tasks_per_child=200,         # Worker执行200个任务后重启

    # === 加速优化 ===
    worker_pool='solo',                     # Windows用solo池（避免fork问题）
    broker_connection_retry_on_startup=True, # 启动时自动重连
    broker_pool_limit=3,                    # 连接池大小
    result_expires=3600,                    # 结果1小时过期（减少Redis存储）
    task_ignore_result=False,               # 需要结果（查询进度用）
    task_track_started=True,                # 追踪任务开始状态
    task_eager_propagates=True,             # eager模式下传播异常
    worker_cancel_long_running_tasks_on_connection_loss=True,

    # === 启动加速（关键！） ===
    worker_enable_remote_control=False,     # 关闭远程控制（省掉broadcast队列）
    worker_hijack_root_logger=False,        # 不接管root logger
    broker_transport_options={
        'visibility_timeout': 3600,         # 任务可见性超时
    },
)

logger.info("Celery应用初始化完成")
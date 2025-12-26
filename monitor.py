import psutil
import time
import logging
import subprocess
import os

logging.basicConfig(
    filename='system_health.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

APP_NAME = "private-gpt-app"
CPU_THRESHOLD = 80.0         
MEM_THRESHOLD = 85.0         

def check_system_stats():
    cpu_usage = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    mem_usage = memory.percent
    
    disk = psutil.disk_usage('/')
    
    log_msg = f"CPU: {cpu_usage}% | MEM: {mem_usage}% | DISK: {disk.percent}%"
    
    if cpu_usage > CPU_THRESHOLD:
        logging.warning(f"HIGH CPU LOAD: {cpu_usage}%")
    
    if mem_usage > MEM_THRESHOLD:
        logging.warning(f"HIGH MEMORY LOAD: {mem_usage}%")
        
    logging.info(log_msg)
    return cpu_usage, mem_usage

def check_app_health():
    try:
        result = subprocess.run(
            ["docker", "inspect", "-f", "{{.State.Running}}", APP_NAME],
            capture_output=True,
            text=True
        )
        is_running = result.stdout.strip() == "true"
        
        if not is_running:
            logging.error(f"ALERT: {APP_NAME} is DOWN!")
            return False
        return True
    except Exception as e:
        logging.error(f"Error checking Docker status: {e}")
        return False

def self_heal():
    logging.info(f"Attempting Self-Healing for {APP_NAME}...")
    try:
        subprocess.run(["docker", "restart", APP_NAME], check=True)
        logging.info(f"SUCCESS: {APP_NAME} was successfully restarted.")
    except Exception as e:
        logging.critical(f"FAILED: Could not restart app. Manual intervention needed.")

if __name__ == "__main__":
    print("System Telemetry & Self-Healing Agent Started...")
    while True:
        check_system_stats()
        is_healthy = check_app_health()
        
        if not is_healthy:
            self_heal()
            
        time.sleep(10)
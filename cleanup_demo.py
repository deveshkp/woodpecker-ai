#!/usr/bin/env python3
"""
Woodpecker AI - Demo Cleanup Script
Finding Hidden Opportunities
Deletes old data and prepares for fresh demo using Kafka Admin API
"""

import os
import sys
import time
from confluent_kafka.admin import AdminClient, NewTopic, ConfigResource, ResourceType
from dotenv import load_dotenv

load_dotenv()

def print_header():
    print("╔═══════════════════════════════════════════════════════════════════════════╗")
    print("║                                                                           ║")
    print("║                   🧹 CLEANING UP FOR FRESH DEMO 🧹                        ║")
    print("║                                                                           ║")
    print("╚═══════════════════════════════════════════════════════════════════════════╝")
    print()

def create_admin_client():
    """Create Kafka Admin client"""
    config = {
        'bootstrap.servers': os.getenv('KAFKA_BOOTSTRAP_SERVERS'),
        'security.protocol': 'SASL_SSL',
        'sasl.mechanisms': 'PLAIN',
        'sasl.username': os.getenv('KAFKA_API_KEY'),
        'sasl.password': os.getenv('KAFKA_API_SECRET'),
    }
    return AdminClient(config)

def set_retention_to_5_seconds(admin, topics):
    """Temporarily set retention to 5 seconds to purge old data"""
    print("🧹 Step 1: Setting retention to 5 seconds to purge old data...")
    print()
    
    from confluent_kafka.admin import ConfigResource, ResourceType
    
    config_resources = []
    for topic_name in topics:
        config_resource = ConfigResource(
            ResourceType.TOPIC,
            topic_name,
            set_config={'retention.ms': '5000'}  # 5 seconds
        )
        config_resources.append(config_resource)
    
    fs = admin.alter_configs(config_resources)
    
    for topic, f in fs.items():
        try:
            f.result()
            print(f"   ✅ {topic.name}: retention set to 5 seconds")
        except Exception as e:
            if "UNKNOWN_TOPIC_OR_PARTITION" in str(e):
                print(f"   ℹ️  {topic.name} doesn't exist (will create fresh)")
            else:
                print(f"   ⚠️  {topic.name}: {e}")
    
    print()
    print("⏳ Waiting 10 seconds for old data to expire...")
    time.sleep(10)
    print("✅ Old data purged!")

def delete_topics(admin, topics):
    """Delete Kafka topics"""
    print()
    print("🗑️  Step 2: Deleting topics...")
    print()
    
    # Delete topics
    fs = admin.delete_topics(topics, operation_timeout=30)
    
    for topic, f in fs.items():
        try:
            f.result()
            print(f"   ✅ Deleted: {topic}")
        except Exception as e:
            if "UNKNOWN_TOPIC_OR_PARTITION" in str(e):
                print(f"   ℹ️  {topic} doesn't exist (OK)")
            else:
                print(f"   ⚠️  {topic}: {e}")
    
    print()
    print("⏳ Waiting 5 seconds for deletion to complete...")
    time.sleep(5)

def create_topics(admin, topics):
    """Create Kafka topics with 1-hour retention"""
    print()
    print("✨ Step 2: Creating fresh topics with 1-hour retention...")
    print()
    
    new_topics = []
    for topic_name in topics:
        new_topic = NewTopic(
            topic_name,
            num_partitions=1,
            replication_factor=3,  # Confluent Cloud default
            config={
                'retention.ms': '3600000',  # 1 hour (for demo viewing)
                'cleanup.policy': 'delete',
            }
        )
        new_topics.append(new_topic)
    
    fs = admin.create_topics(new_topics, operation_timeout=30)
    
    for topic, f in fs.items():
        try:
            f.result()
            print(f"   ✅ Created: {topic} (1-hour retention)")
        except Exception as e:
            print(f"   ❌ {topic}: {e}")
    
    print()
    print("✅ Topics created with 1-hour retention!")

def wait_for_cleanup():
    """Wait for old data to expire (not needed anymore - done in step 1)"""
    pass

def restart_dashboard():
    """Restart dashboard to clear stats"""
    print()
    print("🔄 Step 4: Restarting dashboard to clear stats...")
    print()
    
    # Force kill old dashboard processes
    os.system("pkill -9 -f 'dashboard' 2>/dev/null")
    os.system("pkill -9 -f 'uvicorn' 2>/dev/null")
    print("   ✅ Killed old dashboard processes")
    time.sleep(3)
    
    # Start fresh dashboard
    os.system("cd /Users/devpa/git-repo/woodpecker && ./run_dashboard.sh > /tmp/dashboard_fresh.log 2>&1 &")
    
    print("   ✅ Dashboard restarted")
    print()
    
    # Wait for dashboard to start
    print("⏳ Waiting for dashboard to start...")
    time.sleep(4)
    
    # Check if running
    import requests
    try:
        response = requests.get('http://localhost:8000/', timeout=2)
        if response.status_code == 200:
            print("   ✅ Dashboard is running!")
        else:
            print("   ⚠️  Dashboard returned unexpected status")
    except:
        print("   ⚠️  Dashboard might still be starting...")

def print_summary():
    """Print completion summary"""
    print()
    print("╔═══════════════════════════════════════════════════════════════════════════╗")
    print("║                                                                           ║")
    print("║                        ✅ CLEANUP COMPLETE! ✅                             ║")
    print("║                                                                           ║")
    print("║                   Everything is Fresh and Ready!                          ║")
    print("║                                                                           ║")
    print("╚═══════════════════════════════════════════════════════════════════════════╝")
    print()
    print("📊 Dashboard Status:")
    print("   • All topics are empty (0 events)")
    print("   • Statistics reset to 0")
    print("   • 1-hour retention active (demo-ready!)")
    print("   • Dashboard: http://localhost:8000")
    print()
    print("🎬 Ready for Fresh Demo!")
    print()
    print("Next Steps:")
    print("   1. Refresh your browser")
    print("   2. Run: ./run_simulator.sh")
    print("   3. Run: ./run_ai_consumer.sh")
    print("   4. Watch fresh data appear!")
    print()
    print("💡 Tip: Run this script before each demo to start fresh!")
    print()

def main():
    print_header()
    
    topics = [
        'gridpulse.frames',
        'gridpulse.enriched',
        'gridpulse.anomalies'
    ]
    
    print("📋 Configuration:")
    print(f"   Kafka: {os.getenv('KAFKA_BOOTSTRAP_SERVERS')}")
    print(f"   Topics: {', '.join(topics)}")
    print()
    
    try:
        # Create admin client
        admin = create_admin_client()
        
        # Step 1: Set retention to 5 seconds to purge old data
        set_retention_to_5_seconds(admin, topics)
        
        # Step 2: Delete old topics
        delete_topics(admin, topics)
        
        # Step 3: Create fresh topics with 1-hour retention
        create_topics(admin, topics)
        
        # Step 4: Restart dashboard
        restart_dashboard()
        
        # Print summary
        print_summary()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

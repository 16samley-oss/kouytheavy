# add_completed_at_column.py
"""
Script to add missing completed_at column to enrollments table
Run this script to fix the database schema
"""
import sqlite3
import logging
from app.database import engine
from sqlalchemy import inspect, text

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def add_completed_at_column():
    """Add completed_at column to enrollments table if it doesn't exist"""
    try:
        # Connect directly to SQLite
        db_path = 'codekhmervideo.db'
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if column exists
        cursor.execute("PRAGMA table_info(enrollments)")
        columns = [column[1] for column in cursor.fetchall()]
        
        logger.info(f"Current columns in enrollments table: {columns}")
        
        if 'completed_at' not in columns:
            logger.info("Adding completed_at column to enrollments table...")
            cursor.execute("ALTER TABLE enrollments ADD COLUMN completed_at DATETIME")
            conn.commit()
            logger.info("✅ Column 'completed_at' added successfully")
        else:
            logger.info("✅ 'completed_at' column already exists")
        
        # Verify the column was added
        cursor.execute("PRAGMA table_info(enrollments)")
        updated_columns = [column[1] for column in cursor.fetchall()]
        logger.info(f"Updated columns: {updated_columns}")
        
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        logger.error(f"Error adding column: {e}")
        return False

def add_promo_code_tables():
    """Create promo code tables if they don't exist"""
    try:
        conn = sqlite3.connect('codekhmervideo.db')
        cursor = conn.cursor()
        
        # Create promo_codes table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS promo_codes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code VARCHAR NOT NULL UNIQUE,
                description TEXT,
                discount_type VARCHAR NOT NULL,
                discount_value FLOAT NOT NULL,
                max_uses INTEGER DEFAULT 1,
                current_uses INTEGER DEFAULT 0,
                valid_from DATETIME NOT NULL,
                valid_until DATETIME NOT NULL,
                minimum_purchase FLOAT DEFAULT 0,
                is_active BOOLEAN DEFAULT 1,
                created_by INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME,
                FOREIGN KEY(created_by) REFERENCES users(id)
            )
        """)
        
        # Create course_discounts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS course_discounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                promo_code_id INTEGER NOT NULL,
                course_id INTEGER NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(promo_code_id) REFERENCES promo_codes(id) ON DELETE CASCADE,
                FOREIGN KEY(course_id) REFERENCES courses(id) ON DELETE CASCADE,
                UNIQUE(promo_code_id, course_id)
            )
        """)
        
        # Create promo_code_usages table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS promo_code_usages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                promo_code_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                payment_id INTEGER,
                discount_amount FLOAT NOT NULL,
                original_amount FLOAT NOT NULL,
                final_amount FLOAT NOT NULL,
                used_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(promo_code_id) REFERENCES promo_codes(id) ON DELETE CASCADE,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY(payment_id) REFERENCES payments(id) ON DELETE SET NULL,
                UNIQUE(promo_code_id, payment_id)
            )
        """)
        
        # Create indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS ix_promo_codes_code ON promo_codes (code)")
        cursor.execute("CREATE INDEX IF NOT EXISTS ix_promo_codes_id ON promo_codes (id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS ix_course_discounts_promo_code_id ON course_discounts (promo_code_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS ix_course_discounts_course_id ON course_discounts (course_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS ix_promo_code_usages_promo_code_id ON promo_code_usages (promo_code_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS ix_promo_code_usages_user_id ON promo_code_usages (user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS ix_promo_code_usages_payment_id ON promo_code_usages (payment_id)")
        
        conn.commit()
        
        # Verify tables were created
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        logger.info(f"Tables in database: {[t[0] for t in tables]}")
        
        cursor.close()
        conn.close()
        
        logger.info("✅ Promo code tables created successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error creating promo code tables: {e}")
        return False

def verify_all_tables():
    """Verify all required tables and columns exist"""
    try:
        from sqlalchemy import create_engine, inspect
        from app.config import settings
        
        engine = create_engine(settings.database_url)
        inspector = inspect(engine)
        
        # Check all tables
        required_tables = [
            'users', 'courses', 'enrollments', 'payments', 
            'lessons', 'lesson_progress', 'promo_codes', 
            'course_discounts', 'promo_code_usages'
        ]
        
        existing_tables = inspector.get_table_names()
        logger.info(f"Existing tables: {existing_tables}")
        
        missing_tables = [t for t in required_tables if t not in existing_tables]
        if missing_tables:
            logger.warning(f"Missing tables: {missing_tables}")
        else:
            logger.info("✅ All required tables exist")
        
        # Check enrollments table columns
        if 'enrollments' in existing_tables:
            columns = [col['name'] for col in inspector.get_columns('enrollments')]
            logger.info(f"Enrollments columns: {columns}")
            
            if 'completed_at' not in columns:
                logger.warning("⚠️ 'completed_at' column missing from enrollments table")
                return False
        
        return True
        
    except Exception as e:
        logger.error(f"Error verifying tables: {e}")
        return False

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("🔧 Database Schema Fix Tool")
    logger.info("=" * 60)
    
    # Step 1: Add completed_at column
    logger.info("\n📌 Step 1: Adding completed_at column to enrollments table")
    if add_completed_at_column():
        logger.info("✅ Step 1 complete")
    else:
        logger.error("❌ Step 1 failed")
    
    # Step 2: Create promo code tables
    logger.info("\n📌 Step 2: Creating promo code tables")
    if add_promo_code_tables():
        logger.info("✅ Step 2 complete")
    else:
        logger.error("❌ Step 2 failed")
    
    # Step 3: Verify all tables
    logger.info("\n📌 Step 3: Verifying database schema")
    if verify_all_tables():
        logger.info("✅ Database schema is correct")
    else:
        logger.warning("⚠️ Some schema issues detected")
    
    logger.info("=" * 60)
    logger.info("🎉 Database fix completed")
    logger.info("=" * 60)
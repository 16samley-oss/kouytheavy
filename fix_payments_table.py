# fix_payments_table.py
"""
Complete script to fix payments table schema
Adds missing promo code columns to payments table
"""
import sqlite3
import logging
import os
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_database_path():
    """Get the database file path"""
    # Check if we're on Render with disk
    if os.getenv("RENDER") == "true" and os.getenv("RENDER_DISK_PATH"):
        disk_path = os.getenv("RENDER_DISK_PATH")
        db_path = os.path.join(disk_path, "codekhmervideo.db")
        if os.path.exists(disk_path):
            return db_path
    
    # Default local path
    return "codekhmervideo.db"

def fix_payments_table():
    """Add missing columns to payments table"""
    try:
        db_path = get_database_path()
        logger.info(f"📁 Using database: {db_path}")
        
        # Connect to database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check current columns
        cursor.execute("PRAGMA table_info(payments)")
        columns = [column[1] for column in cursor.fetchall()]
        
        logger.info(f"📊 Current columns in payments table: {columns}")
        
        # Columns to add with their types
        columns_to_add = [
            ('promo_code_id', 'INTEGER'),
            ('original_amount', 'FLOAT'),
            ('discount_amount', 'FLOAT DEFAULT 0.0')
        ]
        
        added_columns = []
        
        # Add missing columns
        for col_name, col_type in columns_to_add:
            if col_name not in columns:
                logger.info(f"➕ Adding column: {col_name} {col_type}")
                try:
                    cursor.execute(f"ALTER TABLE payments ADD COLUMN {col_name} {col_type}")
                    conn.commit()
                    logger.info(f"✅ Added {col_name} column")
                    added_columns.append(col_name)
                except Exception as e:
                    logger.error(f"❌ Failed to add {col_name}: {e}")
            else:
                logger.info(f"✅ {col_name} column already exists")
        
        # Create index for promo_code_id for better performance
        if 'promo_code_id' in columns or 'promo_code_id' in added_columns:
            try:
                cursor.execute("CREATE INDEX IF NOT EXISTS ix_payments_promo_code_id ON payments (promo_code_id)")
                conn.commit()
                logger.info("✅ Created index on promo_code_id")
            except Exception as e:
                logger.warning(f"⚠️ Could not create index: {e}")
        
        # Verify final columns
        cursor.execute("PRAGMA table_info(payments)")
        final_columns = [column[1] for column in cursor.fetchall()]
        logger.info(f"✅ Final columns in payments table: {final_columns}")
        
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error fixing payments table: {e}")
        return False

def verify_payments_table():
    """Verify payments table has all required columns"""
    try:
        db_path = get_database_path()
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("PRAGMA table_info(payments)")
        columns = [column[1] for column in cursor.fetchall()]
        
        required_columns = [
            'id', 'user_id', 'course_id', 'amount', 'currency', 'status',
            'payment_method', 'khqr_md5', 'transaction_id', 'payment_data',
            'promo_code_id', 'original_amount', 'discount_amount',
            'created_at', 'paid_at'
        ]
        
        missing = [col for col in required_columns if col not in columns]
        
        if missing:
            logger.error(f"❌ Missing columns: {missing}")
            return False, missing
        else:
            logger.info("✅ All required columns exist in payments table")
            return True, []
            
    except Exception as e:
        logger.error(f"❌ Error verifying payments table: {e}")
        return False, [str(e)]
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

def recreate_payments_table(backup_data=True):
    """
    Recreate payments table with correct schema (use as last resort)
    WARNING: This will delete all existing payment data!
    """
    try:
        db_path = get_database_path()
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        logger.warning("⚠️ WARNING: This will recreate the payments table and delete all data!")
        if backup_data:
            # Backup existing data
            try:
                cursor.execute("SELECT * FROM payments")
                backup = cursor.fetchall()
                logger.info(f"📦 Backed up {len(backup)} payment records")
            except:
                backup = []
                logger.info("No existing data to backup")
        
        # Drop existing table
        cursor.execute("DROP TABLE IF EXISTS payments")
        logger.info("🗑️ Dropped existing payments table")
        
        # Create new table with correct schema
        cursor.execute("""
            CREATE TABLE payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                course_id INTEGER NOT NULL,
                amount FLOAT NOT NULL,
                currency VARCHAR DEFAULT 'USD',
                status VARCHAR NOT NULL,
                payment_method VARCHAR NOT NULL,
                khqr_md5 VARCHAR,
                transaction_id VARCHAR UNIQUE NOT NULL,
                payment_data JSON DEFAULT '{}',
                promo_code_id INTEGER,
                original_amount FLOAT,
                discount_amount FLOAT DEFAULT 0.0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                paid_at DATETIME,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY(course_id) REFERENCES courses(id) ON DELETE CASCADE,
                FOREIGN KEY(promo_code_id) REFERENCES promo_codes(id) ON DELETE SET NULL
            )
        """)
        logger.info("✅ Created new payments table with correct schema")
        
        # Create indexes
        cursor.execute("CREATE INDEX IF NOT EXISTS ix_payments_user_id ON payments (user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS ix_payments_course_id ON payments (course_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS ix_payments_transaction_id ON payments (transaction_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS ix_payments_khqr_md5 ON payments (khqr_md5)")
        cursor.execute("CREATE INDEX IF NOT EXISTS ix_payments_promo_code_id ON payments (promo_code_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS ix_payments_status ON payments (status)")
        
        conn.commit()
        logger.info("✅ Created all indexes")
        
        conn.close()
        return True
        
    except Exception as e:
        logger.error(f"❌ Error recreating payments table: {e}")
        return False

def main():
    """Main function to run all fixes"""
    logger.info("=" * 60)
    logger.info("🔧 Payments Table Schema Fix Tool")
    logger.info("=" * 60)
    
    # Step 1: Check current schema
    logger.info("\n📌 Step 1: Checking current payments table schema")
    valid, missing = verify_payments_table()
    
    if valid:
        logger.info("✅ Payments table schema is correct!")
        return
    
    # Step 2: Try adding missing columns
    logger.info("\n📌 Step 2: Attempting to add missing columns")
    if fix_payments_table():
        logger.info("✅ Columns added successfully")
    else:
        logger.error("❌ Failed to add columns")
        
        # Step 3: Ask about recreating table
        logger.info("\n📌 Step 3: Consider recreating the payments table")
        logger.warning("⚠️ Would you like to recreate the payments table? (This will DELETE ALL payment data!)")
        response = input("Type 'YES' to proceed, anything else to cancel: ")
        
        if response == "YES":
            logger.info("Recreating payments table...")
            if recreate_payments_table(backup_data=True):
                logger.info("✅ Payments table recreated successfully")
            else:
                logger.error("❌ Failed to recreate payments table")
        else:
            logger.info("Operation cancelled")
    
    # Final verification
    logger.info("\n📌 Final Verification")
    valid, missing = verify_payments_table()
    if valid:
        logger.info("✅ All fixes applied successfully!")
    else:
        logger.error(f"❌ Still missing columns: {missing}")
        logger.error("Please run the script with RECREATE option or fix manually")
    
    logger.info("=" * 60)

if __name__ == "__main__":
    main()
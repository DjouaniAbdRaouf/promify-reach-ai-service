"""
Database Migration Script: SQLite to PostgreSQL
Migrates existing SQLite data to PostgreSQL for production
"""

import sqlite3
import psycopg2
from sqlite3 import connect as sqlite_connect
from psycopg2 import connect as postgres_connect
import os
from dotenv import load_dotenv
import json
from datetime import datetime

load_dotenv()

def migrate_sqlite_to_postgres(sqlite_path: str, postgres_url: str):
    """
    Migrate data from SQLite to PostgreSQL
    """
    print("🗄️  Starting database migration...")
    print(f"   SQLite: {sqlite_path}")
    print(f"   PostgreSQL: {postgres_url}")
    
    try:
        # Connect to SQLite
        print("📡 Connecting to SQLite...")
        sqlite_conn = sqlite_connect(sqlite_path)
        sqlite_cursor = sqlite_conn.cursor()
        
        # Connect to PostgreSQL
        print("📡 Connecting to PostgreSQL...")
        postgres_conn = postgres_connect(postgres_url)
        postgres_cursor = postgres_conn.cursor()
        
        # Drop existing tables if they exist
        print("🧹 Cleaning existing PostgreSQL tables...")
        postgres_cursor.execute("DROP TABLE IF EXISTS emails CASCADE")
        postgres_cursor.execute("DROP TABLE IF EXISTS leads CASCADE")
        postgres_conn.commit()
        
        # Create tables in PostgreSQL
        print("🏗️  Creating PostgreSQL tables...")
        
        # Create leads table
        postgres_cursor.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id SERIAL PRIMARY KEY,
                name VARCHAR NOT NULL,
                website VARCHAR,
                email VARCHAR,
                contact_person VARCHAR,
                phone VARCHAR,
                industry VARCHAR,
                company_size VARCHAR,
                revenue_range VARCHAR,
                location VARCHAR,
                country VARCHAR,
                linkedin_url VARCHAR,
                twitter_url VARCHAR,
                lead_source VARCHAR DEFAULT 'manual',
                lead_score FLOAT DEFAULT 0.0,
                status VARCHAR DEFAULT 'new',
                notes TEXT,
                ai_analysis TEXT,
                ai_insights JSONB,
                custom_tags JSONB,
                last_contacted TIMESTAMP,
                follow_up_date TIMESTAMP,
                created_at TIMESTAMP,
                updated_at TIMESTAMP
            );
        """)
        
        # Create emails table
        postgres_cursor.execute("""
            CREATE TABLE IF NOT EXISTS emails (
                id SERIAL PRIMARY KEY,
                lead_id INTEGER REFERENCES leads(id) ON DELETE CASCADE,
                to_email VARCHAR NOT NULL,
                from_email VARCHAR NOT NULL,
                subject VARCHAR NOT NULL,
                body TEXT NOT NULL,
                status VARCHAR DEFAULT 'draft',
                email_type VARCHAR DEFAULT 'cold_outreach',
                context_data TEXT,
                error_message TEXT,
                sent_at TIMESTAMP,
                opened_at TIMESTAMP,
                replied_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        # Create indexes for better performance
        postgres_cursor.execute("CREATE INDEX IF NOT EXISTS idx_leads_status ON leads(status)")
        postgres_cursor.execute("CREATE INDEX IF NOT EXISTS idx_leads_industry ON leads(industry)")
        postgres_cursor.execute("CREATE INDEX IF NOT EXISTS idx_emails_lead_id ON emails(lead_id)")
        postgres_cursor.execute("CREATE INDEX IF NOT EXISTS idx_emails_status ON emails(status)")
        
        postgres_conn.commit()
        print("✅ Tables created successfully")
        
        # Migrate leads
        print("📊 Migrating leads data...")
        sqlite_cursor.execute("SELECT * FROM leads")
        leads = sqlite_cursor.fetchall()
        columns = [description[0] for description in sqlite_cursor.description]
        
        leads_migrated = 0
        for lead in leads:
            lead_dict = dict(zip(columns, lead))
            
            # Handle JSON fields
            ai_insights = json.dumps(lead_dict.get('ai_insights')) if lead_dict.get('ai_insights') else None
            custom_tags = json.dumps(lead_dict.get('custom_tags')) if lead_dict.get('custom_tags') else None
            
            postgres_cursor.execute("""
                INSERT INTO leads (name, website, email, contact_person, phone, 
                                 industry, company_size, revenue_range, location, 
                                 country, linkedin_url, twitter_url, lead_source, 
                                 lead_score, status, notes, ai_analysis, ai_insights, 
                                 custom_tags, last_contacted, follow_up_date, 
                                 created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 
                        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                lead_dict.get('name'),
                lead_dict.get('website'),
                lead_dict.get('email'),
                lead_dict.get('contact_person'),
                lead_dict.get('phone'),
                lead_dict.get('industry'),
                lead_dict.get('company_size'),
                lead_dict.get('revenue_range'),
                lead_dict.get('location'),
                lead_dict.get('country'),
                lead_dict.get('linkedin_url'),
                lead_dict.get('twitter_url'),
                lead_dict.get('lead_source', 'manual'),
                lead_dict.get('lead_score', 0.0),
                lead_dict.get('status', 'new'),
                lead_dict.get('notes'),
                lead_dict.get('ai_analysis'),
                ai_insights,
                custom_tags,
                lead_dict.get('last_contacted'),
                lead_dict.get('follow_up_date'),
                lead_dict.get('created_at'),
                lead_dict.get('updated_at')
            ))
            leads_migrated += 1
        
        postgres_conn.commit()
        print(f"✅ Migrated {leads_migrated} leads")
        
        # Migrate emails
        print("📧 Migrating emails data...")
        sqlite_cursor.execute("SELECT * FROM emails")
        emails = sqlite_cursor.fetchall()
        columns = [description[0] for description in sqlite_cursor.description]
        
        emails_migrated = 0
        for email in emails:
            email_dict = dict(zip(columns, email))
            
            postgres_cursor.execute("""
                INSERT INTO emails (lead_id, to_email, from_email, subject, body, 
                                 status, email_type, context_data, error_message, 
                                 sent_at, opened_at, replied_at, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                email_dict.get('lead_id'),
                email_dict.get('to_email'),
                email_dict.get('from_email'),
                email_dict.get('subject'),
                email_dict.get('body'),
                email_dict.get('status', 'draft'),
                email_dict.get('email_type', 'cold_outreach'),
                email_dict.get('context_data'),
                email_dict.get('error_message'),
                email_dict.get('sent_at'),
                email_dict.get('opened_at'),
                email_dict.get('replied_at'),
                email_dict.get('created_at'),
                email_dict.get('updated_at')
            ))
            emails_migrated += 1
        
        postgres_conn.commit()
        print(f"✅ Migrated {emails_migrated} emails")
        
        # Close connections
        sqlite_conn.close()
        postgres_conn.close()
        
        print("🎉 Migration completed successfully!")
        print(f"📊 Summary:")
        print(f"   Leads: {leads_migrated}")
        print(f"   Emails: {emails_migrated}")
        print(f"   Total records: {leads_migrated + emails_migrated}")
        
    except Exception as e:
        print(f"❌ Migration failed: {str(e)}")
        raise

if __name__ == "__main__":
    # Configuration
    sqlite_db_path = os.getenv("SQLITE_DB_PATH", "app.db")
    postgres_url = os.getenv("DATABASE_URL")
    
    if not postgres_url:
        print("❌ DATABASE_URL environment variable not set")
        print("Please set your PostgreSQL connection string:")
        print("export DATABASE_URL='postgresql://user:password@host:port/database'")
        exit(1)
    
    if not os.path.exists(sqlite_db_path):
        print(f"❌ SQLite database not found: {sqlite_db_path}")
        exit(1)
    
    # Run migration
    migrate_sqlite_to_postgres(sqlite_db_path, postgres_url)
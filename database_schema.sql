-- Outlines table
CREATE TABLE outlines (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_id VARCHAR(255) UNIQUE NOT NULL,
    book_title TEXT NOT NULL,
    subtitle TEXT,
    target_audience TEXT NOT NULL,
    key_themes JSONB NOT NULL,
    tone VARCHAR(50) NOT NULL,
    chapters JSONB NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Chapters table
CREATE TABLE chapters (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_id VARCHAR(255) NOT NULL,
    chapter_number INTEGER NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    word_count INTEGER NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(job_id, chapter_number)
);

-- eBooks table
CREATE TABLE ebooks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_id VARCHAR(255) UNIQUE NOT NULL,
    user_id VARCHAR(255),
    book_title TEXT NOT NULL,
    total_pages INTEGER NOT NULL,
    total_words INTEGER NOT NULL,
    pdf_url TEXT,
    metadata JSONB NOT NULL,
    generated_at TIMESTAMP WITH TIME ZONE NOT NULL,
    status VARCHAR(50) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better query performance
CREATE INDEX idx_ebooks_user_id ON ebooks(user_id);
CREATE INDEX idx_ebooks_job_id ON ebooks(job_id);
CREATE INDEX idx_chapters_job_id ON chapters(job_id);
CREATE INDEX idx_outlines_job_id ON outlines(job_id);

-- Enable Row Level Security (RLS)
ALTER TABLE ebooks ENABLE ROW LEVEL SECURITY;
ALTER TABLE chapters ENABLE ROW LEVEL SECURITY;
ALTER TABLE outlines ENABLE ROW LEVEL SECURITY;

-- Create policies for user access
CREATE POLICY "Users can view their own ebooks"
    ON ebooks FOR SELECT
    USING (auth.uid()::text = user_id);

CREATE POLICY "Users can insert their own ebooks"
    ON ebooks FOR INSERT
    WITH CHECK (auth.uid()::text = user_id);

-- Create storage bucket for PDFs
INSERT INTO storage.buckets (id, name, public)
VALUES ('ebooks', 'ebooks', true);

-- Storage policy for PDF uploads
CREATE POLICY "Allow authenticated uploads"
    ON storage.objects FOR INSERT
    WITH CHECK (bucket_id = 'ebooks' AND auth.role() = 'authenticated');

CREATE POLICY "Allow public downloads"
    ON storage.objects FOR SELECT
    USING (bucket_id = 'ebooks');
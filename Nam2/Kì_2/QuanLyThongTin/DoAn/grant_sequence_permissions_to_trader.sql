
-- Script: Cấp quyền USAGE và SELECT trên toàn bộ sequence cho vai trò trader
DO $$
DECLARE
    seq RECORD;
BEGIN
    FOR seq IN
        SELECT sequence_schema, sequence_name
        FROM information_schema.sequences
        WHERE sequence_schema = 'public'
    LOOP
        EXECUTE format('GRANT USAGE, SELECT ON SEQUENCE %I.%I TO trader;', seq.sequence_schema, seq.sequence_name);
    END LOOP;
END $$;

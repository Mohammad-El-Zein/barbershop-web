-- ─────────────────────────────────────────────────────────────────────────
-- CLIENT DEMO: "Barber Rooms", Hohe Straße 43, 44139 Dortmund. Only loaded with
-- the `barber-rooms` Spring profile (application-barber-rooms.yml). Repeatable +
-- idempotent: fixed ids and ON CONFLICT DO NOTHING, so values edited in the admin
-- area are never overwritten.
--
-- Sources (December 2026), to be confirmed with the owner before going live:
--   services, prices, durations: planity.com/de-DE/barber-rooms-44139-do
--     (barberrooms.de/leistungen shows every price as 0 €). Not included: laser hair
--     removal (13 treatments, only 5 visible) and the services Planity hides behind
--     "3 weitere Dienstleistungen anzeigen".
--   team: barberrooms.de/team (Planity lists more names: Adil, Kocher, Rabeh, Ferdi).
--   opening hours: Planity Mo–Fr 09–19, Sa 09–18. Fresha says Monday closed, Planity's
--     own "about" text says Tue–Sat 10–20.
-- ─────────────────────────────────────────────────────────────────────────

INSERT INTO tenant (id, name, slug, domain, timezone, default_locale, currency, theme)
VALUES ('b2c0f7e1-0000-4000-8000-000000000001', 'Barber Rooms', 'barber-rooms', NULL,
        'Europe/Berlin', 'de', 'EUR', '{"gold": "#e9c664", "background": "#0c1b1c"}')
ON CONFLICT (id) DO NOTHING;

-- Services: single services, packages, cosmetics (Planity names and prices)
INSERT INTO service (id, tenant_id, name_de, name_en, description_de, description_en,
                     duration_min, price_cents, price_from, sort_order)
VALUES ('b2c0f7e1-0000-4000-8000-000000000101', 'b2c0f7e1-0000-4000-8000-000000000001',
        'Cut & Finish', 'Cut & Finish',
        'Der klassische Haarschnitt: waschen, schneiden, föhnen, stylen.',
        'The classic haircut: wash, cut, blow-dry, style.',
        30, 3400, false, 1),
       ('b2c0f7e1-0000-4000-8000-000000000102', 'b2c0f7e1-0000-4000-8000-000000000001',
        'Shave & Finish', 'Shave & Finish',
        'Die klassische Bartrasur: trimmen, rasieren, heißes Tuch, Bartöl, Aftershave.',
        'The classic beard shave: trim, shave, hot towel, beard oil, aftershave.',
        30, 2900, false, 2),
       ('b2c0f7e1-0000-4000-8000-000000000103', 'b2c0f7e1-0000-4000-8000-000000000001',
        'The Machine', 'The Machine',
        'Waschen und Maschinenschnitt.',
        'Wash and clipper cut.',
        30, 2800, false, 3),
       ('b2c0f7e1-0000-4000-8000-000000000104', 'b2c0f7e1-0000-4000-8000-000000000001',
        'Head Shave', 'Head Shave',
        'Kopfrasur, waschen und Massage.',
        'Head shave, wash and massage.',
        30, 3100, false, 4),
       ('b2c0f7e1-0000-4000-8000-000000000105', 'b2c0f7e1-0000-4000-8000-000000000001',
        'Boys Cut', 'Boys Cut',
        'Für Jungs: waschen, schneiden, föhnen, stylen.',
        'For boys: wash, cut, blow-dry, style.',
        30, 2600, false, 5),
       ('b2c0f7e1-0000-4000-8000-000000000106', 'b2c0f7e1-0000-4000-8000-000000000001',
        'Joe Pesci (Paket)', 'Joe Pesci (package)',
        'Der Most Wanted: Cut & Finish und Shave & Finish.',
        'The most wanted: Cut & Finish and Shave & Finish.',
        60, 5100, false, 6),
       ('b2c0f7e1-0000-4000-8000-000000000107', 'b2c0f7e1-0000-4000-8000-000000000001',
        'Shaft (Paket)', 'Shaft (package)',
        'Head Shave und Shave & Finish.',
        'Head Shave and Shave & Finish.',
        60, 4900, false, 7),
       ('b2c0f7e1-0000-4000-8000-000000000108', 'b2c0f7e1-0000-4000-8000-000000000001',
        'Dad & Son (Paket)', 'Dad & Son (package)',
        'Cut & Finish oder Shave & Finish für Papa, dazu ein Boys Cut.',
        'Cut & Finish or Shave & Finish for dad, plus a Boys Cut.',
        60, 5800, false, 8),
       ('b2c0f7e1-0000-4000-8000-000000000109', 'b2c0f7e1-0000-4000-8000-000000000001',
        'Tony Hamady (Paket)', 'Tony Hamady (package)',
        'Cut & Finish, Shave & Finish und Augenbrauen.',
        'Cut & Finish, Shave & Finish and eyebrows.',
        60, 6400, false, 9),
       ('b2c0f7e1-0000-4000-8000-000000000110', 'b2c0f7e1-0000-4000-8000-000000000001',
        'El Chapo (Paket)', 'El Chapo (package)',
        'Cut & Finish, Shave & Finish, Augenbrauen und Face Waxing.',
        'Cut & Finish, Shave & Finish, eyebrows and face waxing.',
        60, 7400, false, 10),
       ('b2c0f7e1-0000-4000-8000-000000000111', 'b2c0f7e1-0000-4000-8000-000000000001',
        'Augenbrauen', 'Eyebrows',
        'Mit Pinzette oder Faden.',
        'With tweezers or thread.',
        15, 1300, false, 11),
       ('b2c0f7e1-0000-4000-8000-000000000112', 'b2c0f7e1-0000-4000-8000-000000000001',
        'Peel Off Mask', 'Peel Off Mask',
        'Porenöffnung, Black oder Gold Mask, Balsam.',
        'Pore opening, black or gold mask, balm.',
        15, 1500, false, 12),
       ('b2c0f7e1-0000-4000-8000-000000000113', 'b2c0f7e1-0000-4000-8000-000000000001',
        'Gesichtsmassage', 'Face massage',
        'Mit Bio-Öl und Pflegecreme.',
        'With organic oil and care cream.',
        30, 3200, false, 13),
       ('b2c0f7e1-0000-4000-8000-000000000114', 'b2c0f7e1-0000-4000-8000-000000000001',
        'Gesichtsbehandlung „Clean“', 'Facial "Clean"',
        'Klassische Gesichtsbehandlung mit Tiefenreinigung.',
        'Classic facial with deep cleansing.',
        30, 3400, false, 14)
ON CONFLICT (id) DO NOTHING;

-- Barbers (barberrooms.de/team)
INSERT INTO staff (id, tenant_id, name, photo_url, bio_de, bio_en, sort_order)
VALUES ('b2c0f7e1-0000-4000-8000-000000000201', 'b2c0f7e1-0000-4000-8000-000000000001',
        'Ahmed', NULL,
        'Inhaber von Barber Rooms. 15 Jahre Erfahrung im Barbierhandwerk.',
        'Owner of Barber Rooms. 15 years of experience as a barber.', 1),
       ('b2c0f7e1-0000-4000-8000-000000000202', 'b2c0f7e1-0000-4000-8000-000000000001',
        'Rasool', NULL,
        '16 Jahre Erfahrung: Schnitte, Styling und Farbe.',
        '16 years of experience: cuts, styling and colour.', 2),
       ('b2c0f7e1-0000-4000-8000-000000000203', 'b2c0f7e1-0000-4000-8000-000000000001',
        'Dritano', NULL,
        'Präzise Schnitte und kreatives Styling.',
        'Precise cuts and creative styling.', 3),
       ('b2c0f7e1-0000-4000-8000-000000000204', 'b2c0f7e1-0000-4000-8000-000000000001',
        'Fatih', NULL,
        'Präzise Schnitte und kreatives Styling.',
        'Precise cuts and creative styling.', 4)
ON CONFLICT (id) DO NOTHING;

-- Every barber offers every service (unknown who does the cosmetics: adjust in the admin area)
INSERT INTO staff_service (tenant_id, staff_id, service_id)
SELECT 'b2c0f7e1-0000-4000-8000-000000000001', st.id, sv.id
FROM staff st
CROSS JOIN service sv
WHERE st.tenant_id = 'b2c0f7e1-0000-4000-8000-000000000001'
  AND sv.tenant_id = 'b2c0f7e1-0000-4000-8000-000000000001'
  AND st.id::text LIKE 'b2c0f7e1-0000-4000-8000-0000000002__'
  AND sv.id::text LIKE 'b2c0f7e1-0000-4000-8000-0000000001__'
ON CONFLICT DO NOTHING;

-- Working hours, every barber: Mon–Fri 09:00–19:00, Sat 09:00–18:00, Sun closed.
-- Id: 8001 group, last block = barber (2 digits) + weekday (2 digits).
INSERT INTO working_hours (id, tenant_id, staff_id, weekday, start_time, end_time)
SELECT ('b2c0f7e1-0000-4000-8001-00000000' || lpad(s::text, 2, '0') || lpad(d::text, 2, '0'))::uuid,
       'b2c0f7e1-0000-4000-8000-000000000001',
       ('b2c0f7e1-0000-4000-8000-0000000002' || lpad(s::text, 2, '0'))::uuid,
       d,
       '09:00',
       CASE WHEN d = 6 THEN '18:00'::time ELSE '19:00'::time END
FROM generate_series(1, 4) AS s
CROSS JOIN generate_series(1, 6) AS d
ON CONFLICT (id) DO NOTHING;

-- Public shop profile (schema.org data, footer fallback). Only fills empty fields.
UPDATE tenant
SET profile_street      = COALESCE(profile_street, 'Hohe Straße 43'),
    profile_postal_code = COALESCE(profile_postal_code, '44139'),
    profile_city        = COALESCE(profile_city, 'Dortmund'),
    profile_country     = COALESCE(profile_country, 'DE'),
    profile_phone       = COALESCE(profile_phone, '+49 231 13782607'),
    profile_email       = COALESCE(profile_email, 'info@barberrooms.de'),
    profile_price_range = COALESCE(profile_price_range, '€€€')
WHERE id = 'b2c0f7e1-0000-4000-8000-000000000001';

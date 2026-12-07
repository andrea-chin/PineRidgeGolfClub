INSERT INTO public.golf_courses
    (course_name, number_of_holes, par, total_yardage)
VALUES
    ('Pine Ridge Championship Course', 18, 72, 6850),
    ('Pine Ridge Valley Course', 18, 71, 6320),
    ('Pine Ridge Executive Course', 9, 36, 3100);

INSERT INTO public.tournaments
    (tournament_name, tournament_date, course_id)
VALUES
    ('Pine Ridge Winter Open', CURRENT_DATE + 7, 1),
    ('Holiday Golf Classic', CURRENT_DATE + 14, 2),
    ('New Year Invitational', CURRENT_DATE + 35, 1),
    ('Fall Club Championship', CURRENT_DATE - 50, 1),
    ('Autumn Nine-Hole Challenge', CURRENT_DATE - 30, 3);

INSERT INTO public.members
    (first_name, last_name, email, password_hash)
VALUES
    ('Emma', 'Wilson', 'emma@example.com', '!disabled-demo-account'),
    ('James', 'Smith', 'james@example.com', '!disabled-demo-account'),
    ('Daniel', 'Miller', 'daniel@example.com', '!disabled-demo-account'),
    ('Ryan', 'Tan', 'ryan@example.com', '!disabled-demo-account'),
    ('Marcus', 'Johnson', 'marcus@example.com', '!disabled-demo-account'),
    ('Hiroshi', 'Nakamura', 'hiroshi@example.com', '!disabled-demo-account'),
    ('Sofia', 'Garcia', 'sofia@example.com', '!disabled-demo-account'),
    ('Arjun', 'Patel', 'arjun@example.com', '!disabled-demo-account'),
    ('Michelle', 'Lee', 'michelle@example.com', '!disabled-demo-account'),
    ('Carlos', 'Rivera', 'carlos@example.com', '!disabled-demo-account'),
    ('Aisha', 'Rahman', 'aisha@example.com', '!disabled-demo-account'),
    ('Kevin', 'Nguyen', 'kevin@example.com', '!disabled-demo-account'),
    ('Olivia', 'Brown', 'olivia@example.com', '!disabled-demo-account'),
    ('David', 'Kim', 'david@example.com', '!disabled-demo-account'),
    ('Isabella', 'Martinez', 'isabella@example.com', '!disabled-demo-account'),
    ('Ethan', 'Davis', 'ethan@example.com', '!disabled-demo-account'),
    ('Priya', 'Shah', 'priya@example.com', '!disabled-demo-account'),
    ('Jasmine', 'Wong', 'jasmine@example.com', '!disabled-demo-account'),
    ('Yusuf', 'Khalil', 'yusuf@example.com', '!disabled-demo-account'),
    ('Noah', 'Anderson', 'noah@example.com', '!disabled-demo-account'),
    ('Mei Lin', 'Chen', 'meilin@example.com', '!disabled-demo-account'),
    ('Gabriel', 'Santos', 'gabriel@example.com', '!disabled-demo-account'),
    ('Ava', 'Thompson', 'ava@example.com', '!disabled-demo-account'),
    ('Samuel', 'Okafor', 'samuel@example.com', '!disabled-demo-account');

INSERT INTO public.tournament_entries
    (tournament_id, member_id, registration_date, final_score, position)
SELECT
    t.tournament_id,
    m.member_id,
    t.tournament_date - INTERVAL '7 days',
    s.score,
    RANK() OVER (ORDER BY s.score)
FROM (VALUES
    ('daniel@example.com', 71),
    ('ryan@example.com', 74),
    ('marcus@example.com', 77),
    ('hiroshi@example.com', 79),
    ('emma@example.com', 81),
    ('sofia@example.com', 82),
    ('arjun@example.com', 84),
    ('james@example.com', 84),
    ('michelle@example.com', 85),
    ('carlos@example.com', 86),
    ('aisha@example.com', 87),
    ('kevin@example.com', 88),
    ('olivia@example.com', 89),
    ('david@example.com', 89),
    ('isabella@example.com', 91),
    ('ethan@example.com', 92),
    ('priya@example.com', 93),
    ('jasmine@example.com', 94),
    ('yusuf@example.com', 96),
    ('noah@example.com', 98),
    ('meilin@example.com', 99),
    ('gabriel@example.com', 102),
    ('ava@example.com', 105),
    ('samuel@example.com', 109)
) AS s(email, score)
JOIN public.members m ON m.email = s.email
CROSS JOIN public.tournaments t
WHERE t.tournament_name = 'Fall Club Championship';


INSERT INTO public.tournament_entries
    (tournament_id, member_id, registration_date, final_score, position)
SELECT
    t.tournament_id,
    m.member_id,
    t.tournament_date - INTERVAL '7 days',
    s.score,
    RANK() OVER (ORDER BY s.score)
FROM (VALUES
    ('ryan@example.com', 36),
    ('emma@example.com', 38),
    ('daniel@example.com', 39),
    ('kevin@example.com', 40),
    ('sofia@example.com', 41),
    ('james@example.com', 42),
    ('david@example.com', 42),
    ('michelle@example.com', 43),
    ('arjun@example.com', 44),
    ('aisha@example.com', 45),
    ('carlos@example.com', 46),
    ('olivia@example.com', 46),
    ('priya@example.com', 47),
    ('jasmine@example.com', 48),
    ('yusuf@example.com', 49),
    ('ethan@example.com', 51),
    ('meilin@example.com', 52),
    ('gabriel@example.com', 54),
    ('ava@example.com', 57),
    ('samuel@example.com', 60)
) AS s(email, score)
JOIN public.members m ON m.email = s.email
CROSS JOIN public.tournaments t
WHERE t.tournament_name = 'Autumn Nine-Hole Challenge';
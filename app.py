import os
import secrets
import psycopg
from datetime import date, timedelta
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_connection

app = Flask(__name__)
app.secret_key = os.environ["FLASK_SECRET_KEY"]
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/courses")
def courses():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT course_id, course_name, number_of_holes,
                       par, total_yardage
                FROM golf_courses
                ORDER BY course_id
            """)
            courses = cur.fetchall()

    return render_template("courses.html", courses=courses)

def generate_tee_times():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO tee_times
                    (course_id, tee_date, tee_time, max_players)
                SELECT
                    c.course_id,
                    slots.slot_time::date,
                    slots.slot_time::time,
                    4
                FROM golf_courses c
                CROSS JOIN generate_series(
                    (CURRENT_TIMESTAMP AT TIME ZONE 'America/Boise')::date
                        + TIME '07:00',
                    (CURRENT_TIMESTAMP AT TIME ZONE 'America/Boise')::date
                        + 13 + TIME '17:00',
                    INTERVAL '10 minutes'
                ) AS slots(slot_time)
                WHERE slots.slot_time::time
                    BETWEEN TIME '07:00' AND TIME '17:00'
                ON CONFLICT (course_id, tee_date, tee_time)
                DO NOTHING
            """)

@app.route("/tee-times")
def tee_times():
    generate_tee_times()

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT (CURRENT_TIMESTAMP
                    AT TIME ZONE 'America/Boise')::date
            """)
            today = cur.fetchone()[0]
            last_date = today + timedelta(days=13)

            cur.execute("""
                SELECT course_id, course_name
                FROM golf_courses
                ORDER BY course_id
            """)
            courses = cur.fetchall()

            selected_course = request.args.get(
                "course_id", default=courses[0][0], type=int
            )

            if selected_course not in [c[0] for c in courses]:
                selected_course = courses[0][0]

            try:
                selected_date = date.fromisoformat(
                    request.args.get("date", today.isoformat())
                )
            except ValueError:
                selected_date = today

            if selected_date < today or selected_date > last_date:
                selected_date = today

            cur.execute("""
                SELECT
                    t.tee_time_id,
                    c.course_name,
                    TO_CHAR(t.tee_date, 'FMMonth DD, YYYY'),
                    TO_CHAR(t.tee_time, 'FMHH12:MI AM'),
                    t.max_players,
                    t.max_players - COALESCE(SUM(r.num_players), 0)
                        AS available_spots
                FROM tee_times t
                JOIN golf_courses c
                    ON t.course_id = c.course_id
                LEFT JOIN tee_time_reservations r
                    ON t.tee_time_id = r.tee_time_id
                WHERE t.course_id = %s
                    AND t.tee_date = %s
                    AND (t.tee_date + t.tee_time) >=
                        (CURRENT_TIMESTAMP AT TIME ZONE 'America/Boise')
                        + INTERVAL '30 minutes'
                GROUP BY t.tee_time_id, c.course_name
                ORDER BY t.tee_time
            """, (selected_course, selected_date))

            tee_times = cur.fetchall()

    return render_template(
        "tee_times.html",
        tee_times=tee_times,
        courses=courses,
        selected_course=selected_course,
        selected_date=selected_date.isoformat(),
        today=today.isoformat(),
        last_date=last_date.isoformat()
    )

@app.route("/check-email", methods=["POST"])
def check_email():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    token = data.get("csrf_token", "")
    expected_token = session.get("csrf_token", "")

    if not isinstance(token, str) or not expected_token or not secrets.compare_digest(
        token.encode(), expected_token.encode()
    ):
        return jsonify({"error": "Invalid security token"}), 400

    email = data.get("email", "")

    if not isinstance(email, str):
        return jsonify({"error": "Invalid email address"}), 400

    email = email.strip().lower()

    if not email or len(email) > 150 or "@" not in email:
        return jsonify({"error": "Invalid email address"}), 400

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT EXISTS (
                    SELECT 1
                    FROM members
                    WHERE email = %s
                )
            """, (email,))

            exists = cur.fetchone()[0]

    return jsonify({"available": not exists})

@app.route("/register", methods=["GET", "POST"])
def register():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    error = None

    if request.method == "POST":
        token = request.form.get("csrf_token", "")

        if not secrets.compare_digest(
            token.encode(), session["csrf_token"].encode()
        ):
            return "Invalid security token", 400

        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not first_name or not last_name or not email or not password:
            error = "Please fill in all required fields."

        elif len(first_name) > 100 or len(last_name) > 100:
            error = "Name is too long."

        elif len(email) > 150 or "@" not in email:
            error = "Please enter a valid email address."

        elif len(phone) > 30:
            error = "Phone number is too long."

        elif len(password) < 8 or len(password) > 128:
            error = "Password must be between 8 and 128 characters."

        elif password != confirm_password:
            error = "Passwords do not match."

        else:
            password_hash = generate_password_hash(password)

            try:
                with get_connection() as conn:
                    with conn.cursor() as cur:
                        cur.execute("""
                            INSERT INTO members
                            (first_name, last_name, email, phone,
                             password_hash, membership_status, role)
                            VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """, (
                            first_name,
                            last_name,
                            email,
                            phone or None,
                            password_hash,
                            "Active",
                            "member"
                        ))

                return redirect(url_for("login"))

            except psycopg.errors.UniqueViolation:
                error = "An account with this email already exists."

    return render_template(
        "register.html",
        error=error,
        csrf_token=session["csrf_token"]
    )

@app.route("/login", methods=["GET", "POST"])
def login():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    error = None
    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"

    if request.method == "POST":
        token = request.form.get("csrf_token", "")

        if not secrets.compare_digest(
            token.encode(), session["csrf_token"].encode()
        ):
            return "Invalid security token", 400

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            error = "Please enter your email and password."

        elif len(email) > 150 or len(password) > 128:
            error = "Invalid email or password."

        else:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        INSERT INTO login_attempts (email)
                        VALUES (%s)
                        ON CONFLICT (email) DO NOTHING
                    """, (email,))

                    cur.execute("""
                        SELECT failed_attempts,
                               locked_until > clock_timestamp(),
                               last_failed_at <
                                   clock_timestamp() - INTERVAL '5 minutes'
                        FROM login_attempts
                        WHERE email = %s
                        FOR UPDATE
                    """, (email,))

                    attempt = cur.fetchone()

                    if attempt[1]:
                        error = "Too many failed login attempts. Please try again in 5 minutes."

                    else:
                        failed_attempts = 0 if attempt[2] else attempt[0]

                        cur.execute("""
                            SELECT member_id, first_name, password_hash,
                                   role, membership_status
                            FROM members
                            WHERE email = %s
                        """, (email,))

                        member = cur.fetchone()

                        if member and check_password_hash(member[2], password):
                            cur.execute("""
                                DELETE FROM login_attempts
                                WHERE email = %s
                            """, (email,))

                            if member[4] != "Active":
                                error = "Your membership is inactive."

                            else:
                                session.clear()
                                session["member_id"] = member[0]
                                session["first_name"] = member[1]
                                session["role"] = member[3]
                                session["csrf_token"] = secrets.token_hex(32)

                                if is_ajax:
                                    return jsonify({
                                        "success": True,
                                        "redirect": url_for("home")
                                    })

                                return redirect(url_for("home"))

                        else:
                            failed_attempts += 1

                            cur.execute("""
                                UPDATE login_attempts
                                SET failed_attempts = %s,
                                    last_failed_at = clock_timestamp(),
                                    locked_until = CASE
                                        WHEN %s >= 5 THEN
                                            clock_timestamp() + INTERVAL '5 minutes'
                                        ELSE NULL
                                    END
                                WHERE email = %s
                            """, (
                                failed_attempts,
                                failed_attempts,
                                email
                            ))

                            if failed_attempts >= 5:
                                error = "Too many failed login attempts. Please try again in 5 minutes."
                            else:
                                error = "Invalid email or password."

    if is_ajax and request.method == "POST":
        return jsonify({
            "success": False,
            "error": error
        }), 400

    return render_template(
        "login.html",
        error=error,
        csrf_token=session["csrf_token"]
    )

@app.route("/logout", methods=["POST"])
def logout():
    token = request.form.get("csrf_token", "")
    expected_token = session.get("csrf_token", "")

    if not expected_token or not secrets.compare_digest(
        token.encode(), expected_token.encode()
    ):
        return "Invalid security token", 400

    session.clear()
    return redirect(url_for("home"))

@app.route("/book/<int:tee_time_id>", methods=["GET", "POST"])
def book_tee_time(tee_time_id):
    if not session.get("member_id"):
        return redirect(url_for("login"))

    error = None

    if request.method == "POST":
        token = request.form.get("csrf_token", "")
        expected_token = session.get("csrf_token", "")

        if not expected_token or not secrets.compare_digest(
            token.encode(), expected_token.encode()
        ):
            return "Invalid security token", 400

    with get_connection() as conn:
        with conn.cursor() as cur:

            if request.method == "POST":
                cur.execute("""
                    SELECT tee_time_id
                    FROM tee_times
                    WHERE tee_time_id = %s
                    FOR UPDATE
                """, (tee_time_id,))

            cur.execute("""
                SELECT
                    t.tee_time_id,
                    c.course_name,
                    TO_CHAR(t.tee_date, 'FMMonth DD, YYYY'),
                    TO_CHAR(t.tee_time, 'FMHH12:MI AM'),
                    t.max_players,
                    t.max_players - COALESCE(SUM(r.num_players), 0)
                FROM tee_times t
                JOIN golf_courses c
                    ON t.course_id = c.course_id
                LEFT JOIN tee_time_reservations r
                    ON t.tee_time_id = r.tee_time_id
                WHERE t.tee_time_id = %s
                    AND (t.tee_date + t.tee_time) >=
                        (clock_timestamp() AT TIME ZONE 'America/Boise')
                        + INTERVAL '30 minutes'
                    AND t.tee_date <=
                        (clock_timestamp() AT TIME ZONE 'America/Boise')::date + 13
                GROUP BY t.tee_time_id, c.course_name
            """, (tee_time_id,))

            tee_time = cur.fetchone()

            if not tee_time:
                return "This tee time is no longer available.", 400

            if request.method == "POST":
                num_players = request.form.get(
                    "num_players", type=int
                )

                cur.execute("""
                    SELECT member_id
                    FROM members
                    WHERE member_id = %s
                        AND membership_status = 'Active'
                """, (session["member_id"],))

                if not cur.fetchone():
                    return "An active membership is required.", 403

                cur.execute("""
                    SELECT reservation_id
                    FROM tee_time_reservations
                    WHERE member_id = %s
                        AND tee_time_id = %s
                """, (session["member_id"], tee_time_id))

                existing_reservation = cur.fetchone()

                if existing_reservation:
                    error = "You have already booked this tee time."

                elif num_players is None or not 1 <= num_players <= 4:
                    error = "Please select a valid number of players."

                elif num_players > tee_time[5]:
                    error = "There are not enough available spots."

                else:
                    cur.execute("""
                        INSERT INTO tee_time_reservations
                            (member_id, tee_time_id, num_players)
                        VALUES (%s, %s, %s)
                    """, (
                        session["member_id"],
                        tee_time_id,
                        num_players
                    ))

                    flash("Your tee time has been successfully booked!", "success")
                    return redirect(url_for("my_reservations"))

    return render_template(
        "book_tee_time.html",
        tee_time=tee_time,
        error=error
    )

@app.route("/my-reservations")
def my_reservations():
    if not session.get("member_id"):
        return redirect(url_for("login"))

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    r.reservation_id,
                    c.course_name,
                    TO_CHAR(t.tee_date, 'FMMonth DD, YYYY'),
                    TO_CHAR(t.tee_time, 'FMHH12:MI AM'),
                    r.num_players,
                    (t.tee_date + t.tee_time) >
                        (CURRENT_TIMESTAMP AT TIME ZONE 'America/Boise')
                        AS is_upcoming
                FROM tee_time_reservations r
                JOIN tee_times t
                    ON r.tee_time_id = t.tee_time_id
                JOIN golf_courses c
                    ON t.course_id = c.course_id
                WHERE r.member_id = %s
                ORDER BY t.tee_date, t.tee_time
            """, (session["member_id"],))

            reservations = cur.fetchall()

    return render_template(
        "my_reservations.html",
        reservations=reservations
    )

@app.route("/cancel-reservation/<int:reservation_id>", methods=["POST"])
def cancel_reservation(reservation_id):
    if not session.get("member_id"):
        return redirect(url_for("login"))

    token = request.form.get("csrf_token", "")
    expected_token = session.get("csrf_token", "")

    if not expected_token or not secrets.compare_digest(
        token.encode(), expected_token.encode()
    ):
        return "Invalid security token", 400

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                DELETE FROM tee_time_reservations r
                USING tee_times t
                WHERE r.tee_time_id = t.tee_time_id
                    AND r.reservation_id = %s
                    AND r.member_id = %s
                    AND (t.tee_date + t.tee_time) >
                        (clock_timestamp() AT TIME ZONE 'America/Boise')
                RETURNING r.reservation_id
            """, (reservation_id, session["member_id"]))

            cancelled = cur.fetchone()

    if cancelled:
        flash("Your reservation has been successfully cancelled.", "success")
    else:
        flash("This reservation cannot be cancelled.", "error")

    return redirect(url_for("my_reservations"))

@app.route("/tournaments")
def tournaments():
    member_id = session.get("member_id")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    t.tournament_id,
                    t.tournament_name,
                    TO_CHAR(t.tournament_date, 'FMMonth DD, YYYY'),
                    c.course_name,
                    COUNT(e.entry_id),
                    EXISTS (
                        SELECT 1
                        FROM tournament_entries te
                        WHERE te.tournament_id = t.tournament_id
                            AND te.member_id = %s
                    ) AS is_registered,
                    t.tournament_date >=
                        (CURRENT_TIMESTAMP AT TIME ZONE 'America/Boise')::date
                        AS is_upcoming
                FROM tournaments t
                JOIN golf_courses c
                    ON t.course_id = c.course_id
                LEFT JOIN tournament_entries e
                    ON t.tournament_id = e.tournament_id
                GROUP BY t.tournament_id, c.course_name
                ORDER BY t.tournament_date
            """, (member_id,))

            tournaments = cur.fetchall()

    upcoming_tournaments = [t for t in tournaments if t[6]]
    past_tournaments = [t for t in tournaments if not t[6]]

    return render_template(
        "tournaments.html",
        upcoming_tournaments=upcoming_tournaments,
        past_tournaments=past_tournaments
    )

@app.route("/register-tournament/<int:tournament_id>", methods=["POST"])
def register_tournament(tournament_id):
    if not session.get("member_id"):
        return redirect(url_for("login"))

    token = request.form.get("csrf_token", "")
    expected_token = session.get("csrf_token", "")

    if not expected_token or not secrets.compare_digest(
        token.encode(), expected_token.encode()
    ):
        return "Invalid security token", 400

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT member_id
                FROM members
                WHERE member_id = %s
                    AND membership_status = 'Active'
            """, (session["member_id"],))

            if not cur.fetchone():
                return "An active membership is required.", 403

            cur.execute("""
                SELECT tournament_id
                FROM tournaments
                WHERE tournament_id = %s
                    AND tournament_date >=
                        (clock_timestamp() AT TIME ZONE 'America/Boise')::date
            """, (tournament_id,))

            if not cur.fetchone():
                flash("This tournament is not available for registration.", "error")
                return redirect(url_for("tournaments"))

            cur.execute("""
                INSERT INTO tournament_entries
                    (tournament_id, member_id)
                VALUES (%s, %s)
                ON CONFLICT (tournament_id, member_id)
                DO NOTHING
                RETURNING entry_id
            """, (tournament_id, session["member_id"]))

            registered = cur.fetchone()

    if registered:
        flash("You have successfully registered for the tournament!", "success")
    else:
        flash("You are already registered for this tournament.", "error")

    return redirect(url_for("tournaments"))

@app.route("/withdraw-tournament/<int:tournament_id>", methods=["POST"])
def withdraw_tournament(tournament_id):
    if not session.get("member_id"):
        return redirect(url_for("login"))

    token = request.form.get("csrf_token", "")
    expected_token = session.get("csrf_token", "")

    if not expected_token or not secrets.compare_digest(
        token.encode(), expected_token.encode()
    ):
        return "Invalid security token", 400

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                DELETE FROM tournament_entries e
                USING tournaments t
                WHERE e.tournament_id = t.tournament_id
                    AND e.tournament_id = %s
                    AND e.member_id = %s
                    AND t.tournament_date >=
                        (clock_timestamp() AT TIME ZONE 'America/Boise')::date
                RETURNING e.entry_id
            """, (tournament_id, session["member_id"]))

            withdrawn = cur.fetchone()

    if withdrawn:
        flash("You have successfully withdrawn from the tournament.", "success")
    else:
        flash("Unable to withdraw from this tournament.", "error")

    return_page = "my_tournaments" if request.form.get("return_to") == "my_tournaments" else "tournaments"
    return redirect(url_for(return_page))

@app.route("/tournament-results/<int:tournament_id>")
def tournament_results(tournament_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    t.tournament_id,
                    t.tournament_name,
                    TO_CHAR(t.tournament_date, 'FMMonth DD, YYYY'),
                    c.course_name,
                    c.par,
                    c.number_of_holes
                FROM tournaments t
                JOIN golf_courses c
                    ON t.course_id = c.course_id
                WHERE t.tournament_id = %s
                    AND t.tournament_date <
                        (CURRENT_TIMESTAMP AT TIME ZONE
                        'America/Boise')::date
            """, (tournament_id,))

            tournament = cur.fetchone()

            if tournament is None:
                return redirect(url_for("tournaments"))

            cur.execute("""
                SELECT
                    e.position,
                    m.first_name,
                    m.last_name,
                    e.final_score,
                    e.final_score - %s AS score_to_par,
                    COUNT(*) OVER (
                        PARTITION BY e.position
                    ) AS tied_players
                FROM tournament_entries e
                JOIN members m
                    ON e.member_id = m.member_id
                WHERE e.tournament_id = %s
                    AND e.final_score IS NOT NULL
                ORDER BY e.position, m.last_name, m.first_name
            """, (tournament[4], tournament_id))

            results = cur.fetchall()

    return render_template(
        "tournament_results.html",
        tournament=tournament,
        results=results
    )

@app.route("/my-profile")
def my_profile():
    if not session.get("member_id"):
        return redirect(url_for("login"))

    member_id = session["member_id"]

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    first_name,
                    last_name,
                    email,
                    phone,
                    membership_status
                FROM members
                WHERE member_id = %s
            """, (member_id,))

            member = cur.fetchone()

    if member is None:
        session.clear()
        return redirect(url_for("login"))

    return render_template(
        "my_profile.html",
        member=member
    )

@app.route("/my-tournaments")
def my_tournaments():
    if not session.get("member_id"):
        return redirect(url_for("login"))

    member_id = session["member_id"]

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    t.tournament_id,
                    t.tournament_name,
                    TO_CHAR(t.tournament_date, 'FMMonth DD, YYYY'),
                    c.course_name,
                    e.final_score,
                    e.position,
                    e.final_score - c.par AS score_to_par,
                    t.tournament_date >=
                        (CURRENT_TIMESTAMP AT TIME ZONE
                        'America/Boise')::date AS is_upcoming,
                    (
                        SELECT COUNT(*)
                        FROM tournament_entries te
                        WHERE te.tournament_id = e.tournament_id
                            AND te.position = e.position
                    ) AS tied_players
                FROM tournament_entries e
                JOIN tournaments t
                    ON e.tournament_id = t.tournament_id
                JOIN golf_courses c
                    ON t.course_id = c.course_id
                WHERE e.member_id = %s
                ORDER BY t.tournament_date
            """, (member_id,))

            entries = cur.fetchall()

    upcoming_tournaments = [t for t in entries if t[7]]
    past_tournaments = [t for t in entries if not t[7]]

    return render_template(
        "my_tournaments.html",
        upcoming_tournaments=upcoming_tournaments,
        past_tournaments=past_tournaments
    )

@app.route("/edit-profile", methods=["GET", "POST"])
def edit_profile():
    if not session.get("member_id"):
        return redirect(url_for("login"))

    member_id = session["member_id"]

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT first_name, last_name, email, phone
                FROM members
                WHERE member_id = %s
                    AND membership_status = 'Active'
            """, (member_id,))

            member = cur.fetchone()

    if member is None:
        session.clear()
        return redirect(url_for("login"))

    if request.method == "POST":
        token = request.form.get("csrf_token", "")
        expected_token = session.get("csrf_token", "")

        if not expected_token or not secrets.compare_digest(
            token.encode(), expected_token.encode()
        ):
            return "Invalid security token", 400

        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()

        member = (first_name, last_name, email, phone)

        if not first_name or not last_name or not email:
            flash("Please complete all required fields.", "error")
            return render_template("edit_profile.html", member=member)

        if (
            len(first_name) > 100
            or len(last_name) > 100
            or len(email) > 150
            or len(phone) > 30
        ):
            flash("One or more fields are too long.", "error")
            return render_template("edit_profile.html", member=member)

        if email.count("@") != 1 or not all(email.split("@")) or any(c.isspace() for c in email):
            flash("Please enter a valid email address.", "error")
            return render_template("edit_profile.html", member=member)

        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        UPDATE members
                        SET first_name = %s,
                            last_name = %s,
                            email = %s,
                            phone = %s
                        WHERE member_id = %s
                            AND membership_status = 'Active'
                        RETURNING member_id
                    """, (
                        first_name,
                        last_name,
                        email,
                        phone or None,
                        member_id
                    ))

                    updated = cur.fetchone()

            if updated is None:
                session.clear()
                return redirect(url_for("login"))

        except psycopg.errors.UniqueViolation:
            flash("This email address is already in use.", "error")
            return render_template("edit_profile.html", member=member)

        session["first_name"] = first_name
        flash("Your personal information has been updated.", "success")

        return redirect(url_for("my_profile"))

    return render_template("edit_profile.html", member=member)

@app.route("/change-password", methods=["GET", "POST"])
def change_password():
    if not session.get("member_id"):
        return redirect(url_for("login"))

    member_id = session["member_id"]

    if request.method == "POST":
        token = request.form.get("csrf_token", "")
        expected_token = session.get("csrf_token", "")

        if not expected_token or not secrets.compare_digest(
            token.encode(), expected_token.encode()
        ):
            return "Invalid security token", 400

        current_password = request.form.get("current_password", "")
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not current_password or not new_password or not confirm_password:
            flash("Please complete all fields.", "error")
            return render_template("change_password.html")

        if len(new_password) < 8 or len(new_password) > 128:
            flash("Your new password must contain 8 to 128 characters.", "error")
            return render_template("change_password.html")

        if new_password != confirm_password:
            flash("Your new passwords do not match.", "error")
            return render_template("change_password.html")

        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT password_hash
                    FROM members
                    WHERE member_id = %s
                        AND membership_status = 'Active'
                    FOR UPDATE
                """, (member_id,))

                member = cur.fetchone()

                if member is None:
                    session.clear()
                    return redirect(url_for("login"))

                if not check_password_hash(member[0], current_password):
                    flash("Your current password is incorrect.", "error")
                    return render_template("change_password.html")

                if check_password_hash(member[0], new_password):
                    flash("Your new password must be different from your current password.", "error")
                    return render_template("change_password.html")

                new_password_hash = generate_password_hash(new_password)

                cur.execute("""
                    UPDATE members
                    SET password_hash = %s
                    WHERE member_id = %s
                """, (new_password_hash, member_id))

        session["csrf_token"] = secrets.token_hex(32)

        flash("Your password has been changed successfully.", "success")
        return redirect(url_for("my_profile"))

    return render_template("change_password.html")

if __name__ == "__main__":
    app.run(debug=False)

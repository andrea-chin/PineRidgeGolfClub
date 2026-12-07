--
-- PostgreSQL database dump
--

\restrict 0lwy9cFknANOgTm02cIFUGVNZ99ApWArzb6UeJt2aQMDeYaas9U9WnnFPFuMSF2

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

-- Started on 2026-12-06 01:33:26

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- TOC entry 222 (class 1259 OID 16407)
-- Name: golf_courses; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.golf_courses (
    course_id integer NOT NULL,
    course_name character varying(150) NOT NULL,
    number_of_holes integer NOT NULL,
    par integer NOT NULL,
    total_yardage integer NOT NULL,
    CONSTRAINT golf_courses_number_of_holes_check CHECK ((number_of_holes > 0)),
    CONSTRAINT golf_courses_par_check CHECK ((par > 0)),
    CONSTRAINT golf_courses_total_yardage_check CHECK ((total_yardage > 0))
);


--
-- TOC entry 221 (class 1259 OID 16406)
-- Name: golf_courses_course_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.golf_courses_course_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 5097 (class 0 OID 0)
-- Dependencies: 221
-- Name: golf_courses_course_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.golf_courses_course_id_seq OWNED BY public.golf_courses.course_id;


--
-- TOC entry 223 (class 1259 OID 16421)
-- Name: holes; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.holes (
    course_id integer NOT NULL,
    hole_number integer NOT NULL,
    par integer NOT NULL,
    yardage integer NOT NULL,
    CONSTRAINT holes_hole_number_check CHECK ((hole_number > 0)),
    CONSTRAINT holes_par_check CHECK ((par > 0)),
    CONSTRAINT holes_yardage_check CHECK ((yardage > 0))
);


--
-- TOC entry 232 (class 1259 OID 16525)
-- Name: login_attempts; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.login_attempts (
    email character varying(150) NOT NULL,
    failed_attempts integer DEFAULT 0 NOT NULL,
    last_failed_at timestamp with time zone,
    locked_until timestamp with time zone,
    CONSTRAINT login_attempts_failed_attempts_check CHECK ((failed_attempts >= 0))
);


--
-- TOC entry 220 (class 1259 OID 16386)
-- Name: members; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.members (
    member_id integer NOT NULL,
    first_name character varying(100) NOT NULL,
    last_name character varying(100) NOT NULL,
    email character varying(150) NOT NULL,
    phone character varying(30),
    membership_status character varying(20) DEFAULT 'Active'::character varying,
    password_hash text NOT NULL,
    role character varying(20) DEFAULT 'member'::character varying NOT NULL,
    CONSTRAINT members_membership_status_check CHECK (((membership_status)::text = ANY ((ARRAY['Active'::character varying, 'Inactive'::character varying])::text[]))),
    CONSTRAINT members_role_check CHECK (((role)::text = ANY ((ARRAY['member'::character varying, 'staff'::character varying])::text[])))
);


--
-- TOC entry 219 (class 1259 OID 16385)
-- Name: members_member_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.members_member_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 5098 (class 0 OID 0)
-- Dependencies: 219
-- Name: members_member_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.members_member_id_seq OWNED BY public.members.member_id;


--
-- TOC entry 227 (class 1259 OID 16460)
-- Name: tee_time_reservations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tee_time_reservations (
    reservation_id integer NOT NULL,
    member_id integer NOT NULL,
    tee_time_id integer NOT NULL,
    num_players integer DEFAULT 1 NOT NULL,
    reservation_date timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT tee_time_reservations_num_players_check CHECK (((num_players >= 1) AND (num_players <= 4)))
);


--
-- TOC entry 226 (class 1259 OID 16459)
-- Name: tee_time_reservations_reservation_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.tee_time_reservations_reservation_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 5099 (class 0 OID 0)
-- Dependencies: 226
-- Name: tee_time_reservations_reservation_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.tee_time_reservations_reservation_id_seq OWNED BY public.tee_time_reservations.reservation_id;


--
-- TOC entry 225 (class 1259 OID 16439)
-- Name: tee_times; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tee_times (
    tee_time_id integer NOT NULL,
    course_id integer NOT NULL,
    tee_date date NOT NULL,
    tee_time time without time zone NOT NULL,
    max_players integer DEFAULT 4 NOT NULL,
    CONSTRAINT tee_times_max_players_check CHECK (((max_players >= 1) AND (max_players <= 4)))
);


--
-- TOC entry 224 (class 1259 OID 16438)
-- Name: tee_times_tee_time_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.tee_times_tee_time_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 5100 (class 0 OID 0)
-- Dependencies: 224
-- Name: tee_times_tee_time_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.tee_times_tee_time_id_seq OWNED BY public.tee_times.tee_time_id;


--
-- TOC entry 231 (class 1259 OID 16502)
-- Name: tournament_entries; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tournament_entries (
    entry_id integer NOT NULL,
    tournament_id integer NOT NULL,
    member_id integer NOT NULL,
    registration_date timestamp without time zone DEFAULT CURRENT_TIMESTAMP,
    final_score integer,
    "position" integer,
    CONSTRAINT tournament_entries_position_check CHECK ((("position" IS NULL) OR ("position" > 0)))
);


--
-- TOC entry 230 (class 1259 OID 16501)
-- Name: tournament_entries_entry_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.tournament_entries_entry_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 5101 (class 0 OID 0)
-- Dependencies: 230
-- Name: tournament_entries_entry_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.tournament_entries_entry_id_seq OWNED BY public.tournament_entries.entry_id;


--
-- TOC entry 229 (class 1259 OID 16486)
-- Name: tournaments; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tournaments (
    tournament_id integer NOT NULL,
    tournament_name character varying(150) NOT NULL,
    tournament_date date NOT NULL,
    course_id integer NOT NULL
);


--
-- TOC entry 228 (class 1259 OID 16485)
-- Name: tournaments_tournament_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.tournaments_tournament_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- TOC entry 5102 (class 0 OID 0)
-- Dependencies: 228
-- Name: tournaments_tournament_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.tournaments_tournament_id_seq OWNED BY public.tournaments.tournament_id;


--
-- TOC entry 4892 (class 2604 OID 16410)
-- Name: golf_courses course_id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.golf_courses ALTER COLUMN course_id SET DEFAULT nextval('public.golf_courses_course_id_seq'::regclass);


--
-- TOC entry 4889 (class 2604 OID 16389)
-- Name: members member_id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.members ALTER COLUMN member_id SET DEFAULT nextval('public.members_member_id_seq'::regclass);


--
-- TOC entry 4895 (class 2604 OID 16463)
-- Name: tee_time_reservations reservation_id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tee_time_reservations ALTER COLUMN reservation_id SET DEFAULT nextval('public.tee_time_reservations_reservation_id_seq'::regclass);


--
-- TOC entry 4893 (class 2604 OID 16442)
-- Name: tee_times tee_time_id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tee_times ALTER COLUMN tee_time_id SET DEFAULT nextval('public.tee_times_tee_time_id_seq'::regclass);


--
-- TOC entry 4899 (class 2604 OID 16505)
-- Name: tournament_entries entry_id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tournament_entries ALTER COLUMN entry_id SET DEFAULT nextval('public.tournament_entries_entry_id_seq'::regclass);


--
-- TOC entry 4898 (class 2604 OID 16489)
-- Name: tournaments tournament_id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tournaments ALTER COLUMN tournament_id SET DEFAULT nextval('public.tournaments_tournament_id_seq'::regclass);


--
-- TOC entry 4919 (class 2606 OID 16420)
-- Name: golf_courses golf_courses_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.golf_courses
    ADD CONSTRAINT golf_courses_pkey PRIMARY KEY (course_id);


--
-- TOC entry 4921 (class 2606 OID 16432)
-- Name: holes holes_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.holes
    ADD CONSTRAINT holes_pkey PRIMARY KEY (course_id, hole_number);


--
-- TOC entry 4937 (class 2606 OID 16533)
-- Name: login_attempts login_attempts_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.login_attempts
    ADD CONSTRAINT login_attempts_pkey PRIMARY KEY (email);


--
-- TOC entry 4915 (class 2606 OID 16405)
-- Name: members members_email_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.members
    ADD CONSTRAINT members_email_key UNIQUE (email);


--
-- TOC entry 4917 (class 2606 OID 16403)
-- Name: members members_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.members
    ADD CONSTRAINT members_pkey PRIMARY KEY (member_id);


--
-- TOC entry 4927 (class 2606 OID 16474)
-- Name: tee_time_reservations tee_time_reservations_member_id_tee_time_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tee_time_reservations
    ADD CONSTRAINT tee_time_reservations_member_id_tee_time_id_key UNIQUE (member_id, tee_time_id);


--
-- TOC entry 4929 (class 2606 OID 16472)
-- Name: tee_time_reservations tee_time_reservations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tee_time_reservations
    ADD CONSTRAINT tee_time_reservations_pkey PRIMARY KEY (reservation_id);


--
-- TOC entry 4923 (class 2606 OID 16453)
-- Name: tee_times tee_times_course_id_tee_date_tee_time_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tee_times
    ADD CONSTRAINT tee_times_course_id_tee_date_tee_time_key UNIQUE (course_id, tee_date, tee_time);


--
-- TOC entry 4925 (class 2606 OID 16451)
-- Name: tee_times tee_times_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tee_times
    ADD CONSTRAINT tee_times_pkey PRIMARY KEY (tee_time_id);


--
-- TOC entry 4933 (class 2606 OID 16512)
-- Name: tournament_entries tournament_entries_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tournament_entries
    ADD CONSTRAINT tournament_entries_pkey PRIMARY KEY (entry_id);


--
-- TOC entry 4935 (class 2606 OID 16514)
-- Name: tournament_entries tournament_entries_tournament_id_member_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tournament_entries
    ADD CONSTRAINT tournament_entries_tournament_id_member_id_key UNIQUE (tournament_id, member_id);


--
-- TOC entry 4931 (class 2606 OID 16495)
-- Name: tournaments tournaments_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tournaments
    ADD CONSTRAINT tournaments_pkey PRIMARY KEY (tournament_id);


--
-- TOC entry 4938 (class 2606 OID 16433)
-- Name: holes holes_course_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.holes
    ADD CONSTRAINT holes_course_id_fkey FOREIGN KEY (course_id) REFERENCES public.golf_courses(course_id) ON DELETE CASCADE;


--
-- TOC entry 4940 (class 2606 OID 16475)
-- Name: tee_time_reservations tee_time_reservations_member_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tee_time_reservations
    ADD CONSTRAINT tee_time_reservations_member_id_fkey FOREIGN KEY (member_id) REFERENCES public.members(member_id);


--
-- TOC entry 4941 (class 2606 OID 16480)
-- Name: tee_time_reservations tee_time_reservations_tee_time_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tee_time_reservations
    ADD CONSTRAINT tee_time_reservations_tee_time_id_fkey FOREIGN KEY (tee_time_id) REFERENCES public.tee_times(tee_time_id) ON DELETE CASCADE;


--
-- TOC entry 4939 (class 2606 OID 16454)
-- Name: tee_times tee_times_course_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tee_times
    ADD CONSTRAINT tee_times_course_id_fkey FOREIGN KEY (course_id) REFERENCES public.golf_courses(course_id);


--
-- TOC entry 4943 (class 2606 OID 16520)
-- Name: tournament_entries tournament_entries_member_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tournament_entries
    ADD CONSTRAINT tournament_entries_member_id_fkey FOREIGN KEY (member_id) REFERENCES public.members(member_id);


--
-- TOC entry 4944 (class 2606 OID 16515)
-- Name: tournament_entries tournament_entries_tournament_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tournament_entries
    ADD CONSTRAINT tournament_entries_tournament_id_fkey FOREIGN KEY (tournament_id) REFERENCES public.tournaments(tournament_id) ON DELETE CASCADE;


--
-- TOC entry 4942 (class 2606 OID 16496)
-- Name: tournaments tournaments_course_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tournaments
    ADD CONSTRAINT tournaments_course_id_fkey FOREIGN KEY (course_id) REFERENCES public.golf_courses(course_id);


-- Completed on 2026-12-06 01:33:27

--
-- PostgreSQL database dump complete
--

\unrestrict 0lwy9cFknANOgTm02cIFUGVNZ99ApWArzb6UeJt2aQMDeYaas9U9WnnFPFuMSF2


"""One-off, idempotent seed script for local testing/demo: creates a set of
fake member accounts + approved profiles so search, filters, shortlist, and
messaging all have something to show. Not imported by the app at runtime.

Run inside the backend container:
    docker compose exec backend python -m app.scripts.seed_demo_profiles

Safe to re-run - skips any email that already exists.
"""
from datetime import date

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.profile_models import Gender, Profile, ProfileStatus
from app.models.user_models import User
from app.services import search_service, profile_service
from app.services.horoscope_service import NAKSHATRAS, RASHIS

DEMO_PASSWORD = "Passw0rd123"

PROFILES = [
    dict(
        email="sai.kiran.demo@telugumatrimonydemo.com", full_name="Sai Kiran Reddy", gender=Gender.MALE,
        date_of_birth=date(1994, 3, 12), height_cm=176, marital_status="never_married",
        mother_tongue="Telugu", religion="Hindu", caste="Reddy", city="Hyderabad", state="Telangana",
        country="India", highest_education="B.Tech", occupation="Software Engineer", employed_in="private",
        annual_income=1400000, family_type="nuclear", family_status="upper_middle_class",
        father_name="Venkat Reddy", father_occupation="Retired Bank Manager", mother_name="Lakshmi Reddy",
        mother_occupation="Homemaker", siblings_count=1, native_place="Nalgonda",
        about_me="Software engineer in Hyderabad. Enjoy cricket and traveling. Looking for a caring life partner.",
    ),
    dict(
        email="naveen.kumar.demo@telugumatrimonydemo.com", full_name="Naveen Kumar Varma", gender=Gender.MALE,
        date_of_birth=date(1991, 7, 22), height_cm=180, marital_status="never_married",
        mother_tongue="Telugu", religion="Hindu", caste="Kamma", city="Vijayawada", state="Andhra Pradesh",
        country="India", highest_education="MBA", occupation="Bank Manager", employed_in="private",
        annual_income=1800000, family_type="joint", family_status="affluent",
        father_name="Subba Rao Varma", father_occupation="Businessman", mother_name="Padma Varma",
        mother_occupation="Homemaker", siblings_count=2, native_place="Guntur",
        about_me="Working in banking, based in Vijayawada. Family-oriented and looking to settle down soon.",
    ),
    dict(
        email="ravi.teja.demo@telugumatrimonydemo.com", full_name="Ravi Teja Chowdary", gender=Gender.MALE,
        date_of_birth=date(1996, 1, 5), height_cm=173, marital_status="never_married",
        mother_tongue="Telugu", religion="Hindu", caste="Kapu", city="Visakhapatnam", state="Andhra Pradesh",
        country="India", highest_education="M.Tech", occupation="Civil Engineer", employed_in="government",
        annual_income=950000, family_type="nuclear", family_status="middle_class",
        father_name="Ramana Chowdary", father_occupation="Govt Employee", mother_name="Sarala Chowdary",
        mother_occupation="Teacher", siblings_count=1, native_place="Vizianagaram",
        about_me="Civil engineer with the state government. Simple, family-oriented person.",
    ),
    dict(
        email="karthik.rao.demo@telugumatrimonydemo.com", full_name="Karthik Rao Naidu", gender=Gender.MALE,
        date_of_birth=date(1989, 11, 30), height_cm=178, marital_status="divorced",
        mother_tongue="Telugu", religion="Hindu", caste="Naidu", city="Guntur", state="Andhra Pradesh",
        country="India", highest_education="CA", occupation="Chartered Accountant", employed_in="business",
        annual_income=2200000, family_type="nuclear", family_status="affluent",
        father_name="Krishna Naidu", father_occupation="Business Owner", mother_name="Vasantha Naidu",
        mother_occupation="Homemaker", siblings_count=0, native_place="Guntur",
        about_me="Practicing chartered accountant. Divorced, no children, looking for a fresh start.",
    ),
    dict(
        email="arjun.varma.demo@telugumatrimonydemo.com", full_name="Arjun Varma Prasad", gender=Gender.MALE,
        date_of_birth=date(1993, 5, 18), height_cm=182, marital_status="never_married",
        mother_tongue="Telugu", religion="Hindu", caste="Brahmin", sub_caste="Niyogi", city="Tirupati",
        state="Andhra Pradesh", country="India", highest_education="MBBS", occupation="Doctor",
        employed_in="government", annual_income=1600000, family_type="joint", family_status="upper_middle_class",
        father_name="Srinivasa Prasad", father_occupation="Retired Professor", mother_name="Annapurna Prasad",
        mother_occupation="Homemaker", siblings_count=1, native_place="Chittoor",
        about_me="Doctor at a government hospital in Tirupati. Traditional values, easy-going nature.",
    ),
    dict(
        email="imran.baig.demo@telugumatrimonydemo.com", full_name="Imran Baig", gender=Gender.MALE,
        date_of_birth=date(1992, 9, 9), height_cm=175, marital_status="never_married",
        mother_tongue="Urdu", religion="Muslim", caste="Sunni", city="Hyderabad", state="Telangana",
        country="India", highest_education="B.Com", occupation="Business Owner", employed_in="business",
        annual_income=1300000, family_type="joint", family_status="middle_class",
        father_name="Ahmed Baig", father_occupation="Businessman", mother_name="Rukhsana Baig",
        mother_occupation="Homemaker", siblings_count=3, native_place="Hyderabad",
        about_me="Run a family textile business in Hyderabad. Looking for a well-mannered partner.",
    ),
    dict(
        email="david.paul.demo@telugumatrimonydemo.com", full_name="David Paul", gender=Gender.MALE,
        date_of_birth=date(1990, 4, 2), height_cm=177, marital_status="never_married",
        mother_tongue="Telugu", religion="Christian", caste="Baptist", city="Nellore", state="Andhra Pradesh",
        country="India", highest_education="LLB", occupation="Advocate", employed_in="business",
        annual_income=1100000, family_type="nuclear", family_status="middle_class",
        father_name="Paul Samuel", father_occupation="Retired Teacher", mother_name="Mary Paul",
        mother_occupation="Nurse", siblings_count=1, native_place="Nellore",
        about_me="Practicing advocate in Nellore district court. Calm and family-focused.",
    ),
    dict(
        email="sandeep.yadav.demo@telugumatrimonydemo.com", full_name="Sandeep Yadav", gender=Gender.MALE,
        date_of_birth=date(1995, 12, 14), height_cm=170, marital_status="never_married",
        mother_tongue="Telugu", religion="Hindu", caste="Yadav", city="Warangal", state="Telangana",
        country="India", highest_education="B.Pharmacy", occupation="Pharmacist", employed_in="private",
        annual_income=650000, family_type="joint", family_status="middle_class",
        father_name="Ramulu Yadav", father_occupation="Farmer", mother_name="Shanti Yadav",
        mother_occupation="Homemaker", siblings_count=2, native_place="Warangal",
        about_me="Pharmacist running a medical store. Down to earth, close to family.",
    ),
    dict(
        email="sowmya.reddy.demo@telugumatrimonydemo.com", full_name="Sowmya Reddy", gender=Gender.FEMALE,
        date_of_birth=date(1996, 6, 15), height_cm=162, marital_status="never_married",
        mother_tongue="Telugu", religion="Hindu", caste="Reddy", city="Hyderabad", state="Telangana",
        country="India", highest_education="M.Tech", occupation="Data Analyst", employed_in="private",
        annual_income=1200000, family_type="nuclear", family_status="upper_middle_class",
        father_name="Ramesh Reddy", father_occupation="Businessman", mother_name="Sunitha Reddy",
        mother_occupation="Homemaker", siblings_count=1, native_place="Ranga Reddy",
        about_me="Data analyst in Hyderabad, love painting and classical dance. Seeking an understanding partner.",
    ),
    dict(
        email="priya.sri.demo@telugumatrimonydemo.com", full_name="Priya Sri Varma", gender=Gender.FEMALE,
        date_of_birth=date(1994, 2, 28), height_cm=158, marital_status="never_married",
        mother_tongue="Telugu", religion="Hindu", caste="Kamma", city="Vijayawada", state="Andhra Pradesh",
        country="India", highest_education="MBA", occupation="HR Manager", employed_in="private",
        annual_income=1050000, family_type="joint", family_status="affluent",
        father_name="Koteswara Rao Varma", father_occupation="Business Owner", mother_name="Radha Varma",
        mother_occupation="Homemaker", siblings_count=1, native_place="Krishna",
        about_me="HR manager, enjoy reading and cooking. Looking for a well-settled, respectful partner.",
    ),
    dict(
        email="anitha.devi.demo@telugumatrimonydemo.com", full_name="Anitha Devi Chowdary", gender=Gender.FEMALE,
        date_of_birth=date(1992, 10, 3), height_cm=160, marital_status="widowed",
        mother_tongue="Telugu", religion="Hindu", caste="Kapu", city="Visakhapatnam", state="Andhra Pradesh",
        country="India", highest_education="B.Ed", occupation="Government Teacher", employed_in="government",
        annual_income=700000, family_type="nuclear", family_status="middle_class",
        father_name="Appala Naidu", father_occupation="Retired", mother_name="Bharathi Devi",
        mother_occupation="Homemaker", siblings_count=2, native_place="Visakhapatnam",
        about_me="Government school teacher. Widowed, no children. Looking for a mature, understanding partner.",
    ),
    dict(
        email="lakshmi.prasanna.demo@telugumatrimonydemo.com", full_name="Lakshmi Prasanna Rao", gender=Gender.FEMALE,
        date_of_birth=date(1997, 8, 20), height_cm=165, marital_status="never_married",
        mother_tongue="Telugu", religion="Hindu", caste="Brahmin", sub_caste="Vaidiki", city="Tirupati",
        state="Andhra Pradesh", country="India", highest_education="MSc Nursing", occupation="Nurse",
        employed_in="government", annual_income=600000, family_type="joint", family_status="middle_class",
        father_name="Venkateswara Rao", father_occupation="Priest", mother_name="Saraswati Rao",
        mother_occupation="Homemaker", siblings_count=1, native_place="Tirupati",
        about_me="Staff nurse at a government hospital. Traditional, spiritual, and family-oriented.",
    ),
    dict(
        email="divya.sree.demo@telugumatrimonydemo.com", full_name="Divya Sree Naidu", gender=Gender.FEMALE,
        date_of_birth=date(1995, 3, 9), height_cm=163, marital_status="never_married",
        mother_tongue="Telugu", religion="Hindu", caste="Naidu", city="Guntur", state="Andhra Pradesh",
        country="India", highest_education="B.Tech", occupation="Software Engineer", employed_in="private",
        annual_income=1350000, family_type="nuclear", family_status="upper_middle_class",
        father_name="Gopala Naidu", father_occupation="Business Owner", mother_name="Vijaya Naidu",
        mother_occupation="Homemaker", siblings_count=1, native_place="Guntur",
        about_me="Software engineer, currently working remotely from Guntur. Enjoy travel and photography.",
    ),
    dict(
        email="ayesha.khan.demo@telugumatrimonydemo.com", full_name="Ayesha Khan", gender=Gender.FEMALE,
        date_of_birth=date(1993, 11, 11), height_cm=159, marital_status="never_married",
        mother_tongue="Urdu", religion="Muslim", caste="Sunni", city="Hyderabad", state="Telangana",
        country="India", highest_education="B.Com", occupation="Accountant", employed_in="private",
        annual_income=750000, family_type="joint", family_status="middle_class",
        father_name="Ahmed Khan", father_occupation="Shop Owner", mother_name="Farida Khan",
        mother_occupation="Homemaker", siblings_count=2, native_place="Hyderabad",
        about_me="Accountant working in Hyderabad. Family-oriented, enjoy cooking and reading.",
    ),
    dict(
        email="grace.thomas.demo@telugumatrimonydemo.com", full_name="Grace Thomas", gender=Gender.FEMALE,
        date_of_birth=date(1991, 1, 25), height_cm=161, marital_status="never_married",
        mother_tongue="Telugu", religion="Christian", caste="Baptist", city="Nellore", state="Andhra Pradesh",
        country="India", highest_education="MSc", occupation="Lecturer", employed_in="private",
        annual_income=850000, family_type="nuclear", family_status="middle_class",
        father_name="Thomas Samuel", father_occupation="Pastor", mother_name="Ruth Thomas",
        mother_occupation="Homemaker", siblings_count=1, native_place="Nellore",
        about_me="College lecturer in Nellore. Calm, soft-spoken, and enjoy singing.",
    ),
    dict(
        email="swathi.naidu.demo@telugumatrimonydemo.com", full_name="Swathi Naidu Gowda", gender=Gender.FEMALE,
        date_of_birth=date(1998, 4, 17), height_cm=157, marital_status="never_married",
        mother_tongue="Telugu", religion="Hindu", caste="Gowda", city="Karimnagar", state="Telangana",
        country="India", highest_education="B.Sc", occupation="Fashion Designer", employed_in="business",
        annual_income=500000, family_type="joint", family_status="middle_class",
        father_name="Narsimha Gowda", father_occupation="Farmer", mother_name="Padmavathi Gowda",
        mother_occupation="Homemaker", siblings_count=2, native_place="Karimnagar",
        about_me="Run a small boutique in Karimnagar. Creative, cheerful, and love designing clothes.",
    ),
]


def run() -> None:
    db = SessionLocal()
    created = 0
    try:
        for i, data in enumerate(PROFILES):
            email = data["email"]
            if db.query(User).filter(User.email == email).first():
                print(f"skip (exists): {data['full_name']} <{email}>")
                continue

            user = User(email=email, password_hash=hash_password(DEMO_PASSWORD))
            db.add(user)
            db.flush()

            profile_fields = {k: v for k, v in data.items() if k != "email"}
            # Horoscope + partner preferences, so horoscope compatibility and
            # match_service.composite_score have real data to work with
            # instead of every pair landing on the "no data" fallback -
            # see backfill_demo_horoscope_and_preferences.py for the same
            # logic applied to profiles seeded before this existed.
            age = profile_service.compute_age(data["date_of_birth"])
            profile_fields.setdefault("star_nakshatra", NAKSHATRAS[i % len(NAKSHATRAS)])
            profile_fields.setdefault("raasi_moon_sign", RASHIS[i % len(RASHIS)])
            profile_fields.setdefault("pref_age_min", max(18, age - 5))
            profile_fields.setdefault("pref_age_max", age + 5)
            profile_fields.setdefault("pref_height_min_cm", 150)
            profile_fields.setdefault("pref_height_max_cm", 190)
            profile_fields.setdefault("pref_marital_status", ["never_married"])
            profile_fields.setdefault("pref_religion", [data["religion"]] if data.get("religion") else None)
            profile_fields.setdefault("pref_location", data.get("state"))

            profile = Profile(user_id=user.id, photos=[], status=ProfileStatus.APPROVED, **profile_fields)
            db.add(profile)
            db.commit()
            db.refresh(profile)

            search_service.index_profile(profile)
            created += 1
            print(f"created: {data['full_name']} <{email}>")

        print(f"\nDone. {created} new demo profile(s) created (of {len(PROFILES)} defined).")
        print(f"All demo accounts share the password: {DEMO_PASSWORD}")
    finally:
        db.close()


if __name__ == "__main__":
    run()

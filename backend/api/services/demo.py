"""
Private demo accounts.

"Try the demo" creates one temporary account per visitor, already onboarded
and filled with three weeks of sample activity, and signs the visitor in.
Nobody shares a demo password, so nobody can lock the demo or change what
another visitor sees. Demo accounts are deleted 24 hours after creation.
"""
import random
import secrets
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from api.models import DailyLog, Exercise, ExerciseSet, User, WellnessPlan, WorkoutSession
from api.services import generate_wellness_plan
from api.services.gamification import check_and_award_badges

DEMO_EMAIL_DOMAIN = 'demo.fitwell.local'
DEMO_TTL = timedelta(hours=24)


def is_demo_user(user):
    return bool(getattr(user, 'is_authenticated', False) and (user.email or '').endswith('@' + DEMO_EMAIL_DOMAIN))


def purge_expired_demo_users(now=None):
    """Deletes demo accounts older than DEMO_TTL (cascade removes their data)."""
    cutoff = (now or timezone.now()) - DEMO_TTL
    deleted, _ = User.objects.filter(email__endswith='@' + DEMO_EMAIL_DOMAIN, date_joined__lt=cutoff).delete()
    return deleted


@transaction.atomic
def create_demo_user(now=None):
    now = now or timezone.now()
    purge_expired_demo_users(now)
    suffix = secrets.token_hex(3)
    user = User(
        username=f'demo-{suffix}',
        email=f'demo-{suffix}@{DEMO_EMAIL_DOMAIN}',
        first_name='Demo',
        last_name='Visitor',
        is_onboarded=True,
        is_verified=True,
    )
    user.set_unusable_password()
    user.save()

    profile = dict(age=29, gender='female', height=168, weight=64.0, goal='muscle_gain', activity_level='moderate')
    workout_plan, nutrition_plan, health_score = generate_wellness_plan(**profile)
    WellnessPlan.objects.create(user=user, workout_plan=workout_plan, nutrition_plan=nutrition_plan, **profile)

    rng = random.Random(suffix)
    _add_workouts(user, now, rng)
    _add_daily_logs(user, now, rng, start_weight=profile['weight'])

    stats = user.stats
    stats.health_score = health_score
    breakdown = workout_plan.get('analysis', {}).get('breakdown', {})
    stats.fitness_score = breakdown.get('fitness', 0)
    stats.recovery_score = breakdown.get('recovery', 0)
    stats.lifestyle_score = breakdown.get('lifestyle', 0)
    stats.consistency_score = breakdown.get('consistency', stats.consistency_score)
    stats.save()
    stats.add_xp(100 + 50 * user.workout_sessions.count())
    stats.update_streak()
    check_and_award_badges(user)
    return user


def _add_workouts(user, now, rng):
    exercises = list(Exercise.objects.order_by('id')[:12])
    if not exercises:
        return
    for days_ago in (20, 18, 15, 13, 11, 8, 6, 4, 2):
        started = now - timedelta(days=days_ago, hours=rng.randint(0, 3))
        session = WorkoutSession.objects.create(user=user, status='completed', duration_minutes=rng.randint(35, 60))
        volume = 0.0
        for exercise in rng.sample(exercises, k=min(3, len(exercises))):
            for set_number in range(1, 4):
                reps = rng.randint(8, 12)
                weight = float(rng.choice([10, 12.5, 15, 20, 25, 30]))
                ExerciseSet.objects.create(session=session, exercise=exercise, set_number=set_number, reps=reps, weight=weight)
                volume += reps * weight
        # started_at uses auto_now_add, so past dates are written with update().
        WorkoutSession.objects.filter(pk=session.pk).update(
            started_at=started, completed_at=started + timedelta(minutes=session.duration_minutes), total_volume=volume
        )


def _add_daily_logs(user, now, rng, start_weight):
    for days_ago in range(13, -1, -1):
        log = DailyLog.objects.create(
            user=user,
            water_liters=round(rng.uniform(1.5, 2.8), 1),
            sleep_hours=round(rng.uniform(6.0, 8.5), 1),
            mood=rng.randint(6, 9),
            weight=round(start_weight - 0.05 * (13 - days_ago) + rng.uniform(-0.2, 0.2), 1),
        )
        DailyLog.objects.filter(pk=log.pk).update(date=(now - timedelta(days=days_ago)).date())

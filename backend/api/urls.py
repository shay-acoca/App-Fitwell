from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (ArticleViewSet, CommentViewSet, CategoryViewSet, UserViewSet,
                    WellnessPlanViewSet, EmailTokenObtainPairView, ThrottledTokenRefreshView, WorkoutSessionViewSet,
                    ExerciseSetViewSet, ExerciseViewSet, TagViewSet, RecipeViewSet)

app_name = 'api'

router = DefaultRouter()
router.register(r'articles', ArticleViewSet)
router.register(r'comments', CommentViewSet)
router.register(r'categories', CategoryViewSet)
router.register(r'tags', TagViewSet)
router.register(r'users', UserViewSet)
router.register(r'wellness/plans', WellnessPlanViewSet, basename='wellness-plans')
router.register(r'workouts/sessions', WorkoutSessionViewSet, basename='workout-sessions')
router.register(r'workouts/sets', ExerciseSetViewSet, basename='exercise-sets')
router.register(r'exercises', ExerciseViewSet, basename='exercises')
router.register(r'recipes', RecipeViewSet, basename='recipes')

urlpatterns = [
    path('', include(router.urls)),
    path('register/', UserViewSet.as_view({'post': 'register'}), name='register'),
    path('token/', EmailTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', ThrottledTokenRefreshView.as_view(), name='token_refresh'),
]

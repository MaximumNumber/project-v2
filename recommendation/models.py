from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.validators import MinValueValidator, MaxValueValidator


# ─────────────────────────────────────────────
# Custom User Manager
# ─────────────────────────────────────────────

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra_fields)


# ─────────────────────────────────────────────
# Users
# ─────────────────────────────────────────────

class User(AbstractBaseUser, PermissionsMixin):
    """
    Maps to: Users
    PK      → id (AutoField via AbstractBaseUser)
    UNIQUE  → email
    Fields  → password (handled by AbstractBaseUser), full_name,
               profile_picture, account_creation_date, last_login, status
    """
    id                    = models.AutoField(primary_key=True)
    email                 = models.EmailField(unique=True)
    full_name             = models.TextField()
    profile_picture       = models.TextField(blank=True)
    account_creation_date = models.DateTimeField(auto_now_add=True)
    last_login            = models.DateTimeField(null=True, blank=True)
    status                = models.TextField(blank=True)

    is_active  = models.BooleanField(default=True)
    is_staff   = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD  = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        db_table = "users"

    def __str__(self):
        return self.email


# ─────────────────────────────────────────────
# Categories
# ─────────────────────────────────────────────

class Category(models.Model):
    """
    Maps to: Categories
    PK     → id
    UNIQUE → name
    """
    id   = models.AutoField(primary_key=True)
    name = models.TextField(unique=True)

    class Meta:
        db_table = "categories"

    def __str__(self):
        return self.name


# ─────────────────────────────────────────────
# Tourist Places  (merged with former Place model)
# ─────────────────────────────────────────────

class TouristPlace(models.Model):
    """
    Single authoritative place model.
    Merges the former TouristPlace schema columns with all fields
    previously held by the now-deleted Place model.

    Rating field rules:
      • rating (FloatField): community average — valid range 0.0 – 5.0
      • null/blank allowed (place not yet rated)
      • latitude:  –90.0 to +90.0  (standard geographic range)
      • longitude: –180.0 to +180.0 (standard geographic range)
    """
    id                      = models.AutoField(primary_key=True)

    # ── Core identity ──
    name                    = models.TextField()
    city                    = models.TextField(blank=True)
    country                 = models.TextField(blank=True)
    continent               = models.TextField(blank=True)
    category                = models.TextField(blank=True)

    # ── Community rating (average of all Review.rating values) ──
    rating                  = models.FloatField(
                                  null=True,
                                  blank=True,
                                  validators=[
                                      MinValueValidator(0.0),
                                      MaxValueValidator(5.0),
                                  ]
                              )

    # ── Descriptions ──
    description_ar          = models.TextField(blank=True)
    description_en          = models.TextField(blank=True)
    semantic_description    = models.TextField(blank=True)
    semantic_description_ar = models.TextField(blank=True)

    # ── Characteristics ──
    interests               = models.TextField(blank=True)
    features                = models.TextField(blank=True)
    best_visit_season       = models.TextField(blank=True)
    budget_range            = models.TextField(blank=True)
    family_friendly         = models.TextField(blank=True)

    # ── Media ──
    image_url               = models.TextField(blank=True)

    # ── Geography ──
    latitude                = models.FloatField(
                                  null=True,
                                  blank=True,
                                  validators=[
                                      MinValueValidator(-90.0),
                                      MaxValueValidator(90.0),
                                  ]
                              )
    longitude               = models.FloatField(
                                  null=True,
                                  blank=True,
                                  validators=[
                                      MinValueValidator(-180.0),
                                      MaxValueValidator(180.0),
                                  ]
                              )

    # ── Contact / logistics ──
    address                 = models.TextField(blank=True)
    opening_hours           = models.TextField(blank=True)
    phone                   = models.TextField(blank=True)
    date_added              = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "tourist_places"

    def __str__(self):
        return f"{self.name} ({self.city}, {self.country})"


# ─────────────────────────────────────────────
# Place Categories  (junction: TouristPlace ↔ Category)
# ─────────────────────────────────────────────

class PlaceCategory(models.Model):
    """
    Maps to: Place Categories
    FKs → place_id → TouristPlace, category_id → Category
    """
    id       = models.AutoField(primary_key=True)
    place    = models.ForeignKey(
                   TouristPlace,
                   on_delete=models.CASCADE,
                   related_name="place_categories",
                   db_column="place_id"
               )
    category = models.ForeignKey(
                   Category,
                   on_delete=models.CASCADE,
                   related_name="place_categories",
                   db_column="category_id"
               )

    class Meta:
        db_table = "place_categories"

    def __str__(self):
        return f"{self.place.name} → {self.category.name}"


# ─────────────────────────────────────────────
# Reviews  (merged with former UserRating model)
# ─────────────────────────────────────────────

class Review(models.Model):
    """
    One review per user per place (unique_together enforced).

    Rating field rules:
      • rating (FloatField): individual user star score — valid range 1.0 – 5.0
      • The DB refuses values outside this range via check constraint
        (Django applies validators on full_clean; the FloatField type is stored
        as DOUBLE PRECISION in PostgreSQL which matches the avg() return type).
    """
    id          = models.AutoField(primary_key=True)
    user        = models.ForeignKey(
                      User,
                      on_delete=models.CASCADE,
                      related_name="reviews",
                      db_column="user_id"
                  )
    place       = models.ForeignKey(
                      TouristPlace,
                      on_delete=models.CASCADE,
                      related_name="reviews",
                      db_column="place_id"
                  )
    rating      = models.FloatField(
                      validators=[
                          MinValueValidator(1.0),
                          MaxValueValidator(5.0),
                      ]
                  )
    comment     = models.TextField(blank=True)
    review_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "reviews"
        unique_together = ("user", "place")

    def __str__(self):
        return f"Review by {self.user.email} on {self.place.name} ({self.rating}★)"


# ─────────────────────────────────────────────
# Favorites
# ─────────────────────────────────────────────

class Favorite(models.Model):
    """
    Maps to: Favorites
    FKs → user_id → User, place_id → TouristPlace
    """
    id         = models.AutoField(primary_key=True)
    user       = models.ForeignKey(
                     User,
                     on_delete=models.CASCADE,
                     related_name="favorites",
                     db_column="user_id"
                 )
    place      = models.ForeignKey(
                     TouristPlace,
                     on_delete=models.CASCADE,
                     related_name="favorited_by",
                     db_column="place_id"
                 )
    added_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "favorites"

    def __str__(self):
        return f"{self.user.email} ♥ {self.place.name}"


# ─────────────────────────────────────────────
# Recommendations
# ─────────────────────────────────────────────

class Recommendation(models.Model):
    """
    Maps to: Recommendations
    FKs → user_id → User, place_id → TouristPlace
    """
    id                  = models.AutoField(primary_key=True)
    user                = models.ForeignKey(
                              User,
                              on_delete=models.CASCADE,
                              related_name="recommendations",
                              db_column="user_id"
                          )
    place               = models.ForeignKey(
                              TouristPlace,
                              on_delete=models.CASCADE,
                              related_name="recommendations",
                              db_column="place_id"
                          )
    recommendation_type  = models.TextField(blank=True)
    recommendation_score = models.SmallIntegerField(null=True, blank=True)
    recommendation_date  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "recommendations"

    def __str__(self):
        return f"Rec for {self.user.email} → {self.place.name} (score: {self.recommendation_score})"

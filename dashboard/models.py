from django.db import models


class Video(models.Model):
    STAGE_IDEA = "idea"
    STAGE_SCRIPTING = "scripting"
    STAGE_RECORDING = "recording"
    STAGE_EDITING = "editing"
    STAGE_PUBLISHED = "published"
    STAGE_CHOICES = [
        (STAGE_IDEA, "Idea"),
        (STAGE_SCRIPTING, "Scripting"),
        (STAGE_RECORDING, "Recording"),
        (STAGE_EDITING, "Editing"),
        (STAGE_PUBLISHED, "Published"),
    ]

    title = models.CharField(max_length=255)
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, default=STAGE_IDEA)
    notes = models.TextField(blank=True)
    target_date = models.DateField(null=True, blank=True)
    published_date = models.DateField(null=True, blank=True)
    youtube_video_id = models.CharField(max_length=32, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return self.title


class VideoLink(models.Model):
    KIND_LINK = "link"
    KIND_SPONSOR = "sponsor"
    KIND_TODO = "todo"
    KIND_IDEA = "idea"
    KIND_OTHER = "other"
    KIND_CHOICES = [
        (KIND_LINK, "Link"),
        (KIND_SPONSOR, "Sponsor"),
        (KIND_TODO, "Todo"),
        (KIND_IDEA, "Idea"),
        (KIND_OTHER, "Other"),
    ]

    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name="links")
    kind = models.CharField(max_length=20, choices=KIND_CHOICES, default=KIND_LINK)
    label = models.CharField(max_length=255)
    url = models.URLField(blank=True)
    done = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_kind_display()}: {self.label}"


class YoutubeChannelStats(models.Model):
    subscriber_count = models.PositiveBigIntegerField(default=0)
    view_count = models.PositiveBigIntegerField(default=0)
    video_count = models.PositiveBigIntegerField(default=0)
    watch_time_minutes = models.PositiveBigIntegerField(null=True, blank=True)
    synced_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Youtube channel stats"

    def __str__(self):
        return f"Channel stats @ {self.synced_at:%Y-%m-%d %H:%M}"


class YoutubeVideoStats(models.Model):
    youtube_video_id = models.CharField(max_length=32, unique=True)
    title = models.CharField(max_length=255, blank=True)
    views = models.PositiveBigIntegerField(default=0)
    likes = models.PositiveBigIntegerField(default=0)
    comments = models.PositiveBigIntegerField(default=0)
    watch_time_minutes = models.PositiveBigIntegerField(null=True, blank=True)
    average_view_duration = models.PositiveIntegerField(null=True, blank=True)
    estimated_revenue = models.FloatField(null=True, blank=True)
    synced_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-views"]
        verbose_name_plural = "Youtube video stats"

    def __str__(self):
        return self.title or self.youtube_video_id


class SteamGame(models.Model):
    appid = models.PositiveIntegerField(unique=True)
    name = models.CharField(max_length=255)
    playtime_forever_minutes = models.PositiveIntegerField(default=0)
    playtime_2weeks_minutes = models.PositiveIntegerField(null=True, blank=True)
    icon_url = models.URLField(blank=True)
    synced_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-playtime_forever_minutes"]

    def __str__(self):
        return self.name


class SteamPlayerSummary(models.Model):
    persona_name = models.CharField(max_length=255, blank=True)
    avatar_url = models.URLField(blank=True)
    profile_url = models.URLField(blank=True)
    synced_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Steam player summaries"

    def __str__(self):
        return self.persona_name or "Steam player"


class SyncLog(models.Model):
    SOURCE_YOUTUBE = "youtube"
    SOURCE_STEAM = "steam"
    SOURCE_CHOICES = [
        (SOURCE_YOUTUBE, "YouTube"),
        (SOURCE_STEAM, "Steam"),
    ]
    STATUS_SUCCESS = "success"
    STATUS_ERROR = "error"
    STATUS_CHOICES = [
        (STATUS_SUCCESS, "Success"),
        (STATUS_ERROR, "Error"),
    ]

    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    started_at = models.DateTimeField()
    finished_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    message = models.TextField(blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"{self.source} sync @ {self.started_at:%Y-%m-%d %H:%M} ({self.status})"

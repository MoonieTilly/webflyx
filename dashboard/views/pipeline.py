from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from ..forms import VideoForm, VideoLinkForm
from ..models import Video


def pipeline_board(request):
    videos = Video.objects.all()
    stages = [
        (value, label, videos.filter(stage=value))
        for value, label in Video.STAGE_CHOICES
    ]
    return render(request, "dashboard/pipeline_board.html", {"stages": stages})


def video_new(request):
    if request.method == "POST":
        form = VideoForm(request.POST)
        if form.is_valid():
            video = form.save()
            messages.success(request, f'Added "{video.title}".')
            return redirect("pipeline_board")
    else:
        form = VideoForm()
    return render(request, "dashboard/video_form.html", {"form": form, "is_new": True})


def video_detail(request, pk):
    video = get_object_or_404(Video, pk=pk)
    link_form = VideoLinkForm()
    return render(
        request,
        "dashboard/video_detail.html",
        {"video": video, "link_form": link_form},
    )


def video_edit(request, pk):
    video = get_object_or_404(Video, pk=pk)
    if request.method == "POST":
        form = VideoForm(request.POST, instance=video)
        if form.is_valid():
            form.save()
            messages.success(request, f'Updated "{video.title}".')
            return redirect("video_detail", pk=video.pk)
    else:
        form = VideoForm(instance=video)
    return render(
        request, "dashboard/video_form.html", {"form": form, "video": video, "is_new": False}
    )


def video_move_stage(request, pk):
    video = get_object_or_404(Video, pk=pk)
    if request.method == "POST":
        stage = request.POST.get("stage")
        if stage in dict(Video.STAGE_CHOICES):
            video.stage = stage
            video.save(update_fields=["stage", "updated_at"])
            messages.success(request, f'Moved "{video.title}" to {video.get_stage_display()}.')
    return redirect(request.POST.get("next") or "pipeline_board")


def video_delete(request, pk):
    video = get_object_or_404(Video, pk=pk)
    if request.method == "POST":
        title = video.title
        video.delete()
        messages.success(request, f'Deleted "{title}".')
        return redirect("pipeline_board")
    return render(request, "dashboard/video_confirm_delete.html", {"video": video})


def video_add_link(request, pk):
    video = get_object_or_404(Video, pk=pk)
    if request.method == "POST":
        form = VideoLinkForm(request.POST)
        if form.is_valid():
            link = form.save(commit=False)
            link.video = video
            link.save()
            messages.success(request, f'Added "{link.label}".')
    return redirect("video_detail", pk=video.pk)


def video_link_toggle(request, pk, link_id):
    video = get_object_or_404(Video, pk=pk)
    link = get_object_or_404(video.links, pk=link_id)
    if request.method == "POST":
        link.done = not link.done
        link.save(update_fields=["done"])
    return redirect("video_detail", pk=video.pk)


def video_link_delete(request, pk, link_id):
    video = get_object_or_404(Video, pk=pk)
    link = get_object_or_404(video.links, pk=link_id)
    if request.method == "POST":
        link.delete()
        messages.success(request, "Removed.")
    return redirect("video_detail", pk=video.pk)

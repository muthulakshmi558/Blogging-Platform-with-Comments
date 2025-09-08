from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.core.mail import send_mail
from django.conf import settings
from .models import Post, Comment, Subscriber
from .forms import RegisterForm, CommentForm, SubscriberForm
from django.contrib import messages

# Home / ListView
class PostListView(ListView):
    model = Post
    template_name = "blog/home.html"
    context_object_name = "posts"
    paginate_by = 6

    def get_queryset(self):
        queryset = Post.objects.all().order_by("-created_at")
        query = self.request.GET.get("query")
        if query:
            queryset = queryset.filter(title__icontains=query)
        return queryset


# DetailView + Comments
class PostDetailView(DetailView):
    model = Post
    template_name = "blog/post_detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = CommentForm()
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = CommentForm(request.POST)
        if form.is_valid() and request.user.is_authenticated:
            comment = form.save(commit=False)
            comment.post = self.object
            comment.user = request.user
            comment.save()
        return redirect("post-detail", pk=self.object.pk)


# Create Post
class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    fields = ["title", "content", "image", "categories"]
    template_name = "blog/post_form.html"

    def form_valid(self, form):
        form.instance.author = self.request.user
        response = super().form_valid(form)
        # Send email to subscribers
        subscribers = Subscriber.objects.all()
        emails = [s.email for s in subscribers]
        if emails:
            send_mail(
                subject=f"New Blog: {form.instance.title}",
                message=form.instance.content[:200],
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=emails,
                fail_silently=True,
            )
        return response


# Update Post
class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Post
    fields = ["title", "content", "image", "categories"]
    template_name = "blog/post_form.html"

    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author


# Delete Post
class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Post
    success_url = "/"
    template_name = "blog/post_confirm_delete.html"

    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author


# Register
def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = RegisterForm()
    return render(request, "blog/register.html", {"form": form})

def subscribe(request):
    if request.method == "POST":
        email = request.POST.get("email")
        if email:
            subscriber, created = Subscriber.objects.get_or_create(email=email)
            if created:
                # Send welcome email
                send_mail(
                    subject="Subscription Successful",
                    message="Thank you for subscribing to MyBlog!",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[email],
                    fail_silently=False,
                )
                messages.success(request, "Subscribed successfully! Check your email.")
            else:
                messages.info(request, "You are already subscribed.")
    return redirect("home") 
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate, get_user_model
from django.db.models import Q
from .models import Post, Comment, Like, Event, EventRegistration, Connection, Message
from .serializers import (
    UserSerializer, UserRegistrationSerializer, PostSerializer,
    CommentSerializer, EventSerializer, EventRegistrationSerializer,
    ConnectionSerializer, MessageSerializer
)

User = get_user_model()


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register(request):
    """User registration endpoint"""
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'user': UserSerializer(user).data,
            'token': token.key
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login(request):
    """User login endpoint"""
    email = request.data.get('email')
    password = request.data.get('password')
    
    if not email or not password:
        return Response({'error': 'Email and password required'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    user = authenticate(request, username=email, password=password)
    if user:
        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'user': UserSerializer(user).data,
            'token': token.key
        })
    return Response({'error': 'Invalid credentials'}, 
                   status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def logout(request):
    """User logout endpoint"""
    request.user.auth_token.delete()
    return Response({'message': 'Logged out successfully'})


class UserViewSet(viewsets.ModelViewSet):
    """ViewSet for User model"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = User.objects.all()
        search = self.request.query_params.get('search', None)
        graduation_year = self.request.query_params.get('graduation_year', None)
        major = self.request.query_params.get('major', None)
        
        if search:
            queryset = queryset.filter(
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(username__icontains=search) |
                Q(current_company__icontains=search)
            )
        if graduation_year:
            queryset = queryset.filter(graduation_year=graduation_year)
        if major:
            queryset = queryset.filter(major__icontains=major)
        
        return queryset

    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user profile"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=['put', 'patch'])
    def update_profile(self, request):
        """Update current user profile"""
        serializer = self.get_serializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PostViewSet(viewsets.ModelViewSet):
    """ViewSet for Post model"""
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def get_queryset(self):
        queryset = Post.objects.all()
        author = self.request.query_params.get('author', None)
        if author:
            queryset = queryset.filter(author__id=author)
        return queryset

    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        """Like a post"""
        post = self.get_object()
        like, created = Like.objects.get_or_create(post=post, user=request.user)
        if not created:
            like.delete()
            return Response({'message': 'Post unliked'})
        return Response({'message': 'Post liked'})

    @action(detail=True, methods=['post'])
    def comment(self, request, pk=None):
        """Add comment to post"""
        post = self.get_object()
        serializer = CommentSerializer(data={**request.data, 'post': post.id})
        if serializer.is_valid():
            serializer.save(author=request.user, post=post)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class EventViewSet(viewsets.ModelViewSet):
    """ViewSet for Event model"""
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)

    def get_queryset(self):
        queryset = Event.objects.all()
        upcoming = self.request.query_params.get('upcoming', None)
        organizer = self.request.query_params.get('organizer', None)
        
        if upcoming:
            from django.utils import timezone
            queryset = queryset.filter(event_date__gte=timezone.now())
        if organizer:
            queryset = queryset.filter(organizer__id=organizer)
        
        return queryset

    @action(detail=True, methods=['post'])
    def register(self, request, pk=None):
        """Register for an event"""
        event = self.get_object()
        
        if event.max_attendees:
            current_count = event.registrations.count()
            if current_count >= event.max_attendees:
                return Response({'error': 'Event is full'}, 
                              status=status.HTTP_400_BAD_REQUEST)
        
        registration, created = EventRegistration.objects.get_or_create(
            event=event, user=request.user
        )
        if not created:
            registration.delete()
            return Response({'message': 'Registration cancelled'})
        return Response({'message': 'Registered successfully'})

    @action(detail=True, methods=['get'])
    def attendees(self, request, pk=None):
        """Get event attendees"""
        event = self.get_object()
        registrations = event.registrations.all()
        serializer = EventRegistrationSerializer(registrations, many=True)
        return Response(serializer.data)


class ConnectionViewSet(viewsets.ModelViewSet):
    """ViewSet for Connection model"""
    queryset = Connection.objects.all()
    serializer_class = ConnectionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return Connection.objects.filter(
            Q(from_user=user) | Q(to_user=user)
        )

    def create(self, request, *args, **kwargs):
        to_user_id = request.data.get('to_user')
        try:
            to_user = User.objects.get(id=to_user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, 
                          status=status.HTTP_404_NOT_FOUND)
        
        if to_user == request.user:
            return Response({'error': 'Cannot connect to yourself'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        existing = Connection.objects.filter(
            Q(from_user=request.user, to_user=to_user) |
            Q(from_user=to_user, to_user=request.user)
        ).first()
        
        if existing:
            return Response({'error': 'Connection already exists'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        connection = Connection.objects.create(
            from_user=request.user, to_user=to_user
        )
        return Response(ConnectionSerializer(connection).data, 
                       status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        """Accept a connection request"""
        connection = self.get_object()
        if connection.to_user != request.user:
            return Response({'error': 'Not authorized'}, 
                          status=status.HTTP_403_FORBIDDEN)
        connection.status = 'accepted'
        connection.save()
        return Response(ConnectionSerializer(connection).data)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject a connection request"""
        connection = self.get_object()
        if connection.to_user != request.user:
            return Response({'error': 'Not authorized'}, 
                          status=status.HTTP_403_FORBIDDEN)
        connection.status = 'rejected'
        connection.save()
        return Response(ConnectionSerializer(connection).data)

    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Get pending connection requests"""
        connections = Connection.objects.filter(
            to_user=request.user, status='pending'
        )
        serializer = ConnectionSerializer(connections, many=True)
        return Response(serializer.data)


class MessageViewSet(viewsets.ModelViewSet):
    """ViewSet for Message model"""
    queryset = Message.objects.all()
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return Message.objects.filter(
            Q(sender=user) | Q(recipient=user)
        )

    def create(self, request, *args, **kwargs):
        recipient_id = request.data.get('recipient')
        content = request.data.get('content')
        
        try:
            recipient = User.objects.get(id=recipient_id)
        except User.DoesNotExist:
            return Response({'error': 'Recipient not found'}, 
                          status=status.HTTP_404_NOT_FOUND)
        
        message = Message.objects.create(
            sender=request.user, recipient=recipient, content=content
        )
        return Response(MessageSerializer(message).data, 
                       status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def conversation(self, request):
        """Get conversation with a user"""
        user_id = request.query_params.get('user_id')
        if not user_id:
            return Response({'error': 'user_id required'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        messages = Message.objects.filter(
            Q(sender=request.user, recipient__id=user_id) |
            Q(sender__id=user_id, recipient=request.user)
        ).order_by('created_at')
        
        # Mark as read
        messages.filter(recipient=request.user, read=False).update(read=True)
        
        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def unread(self, request):
        """Get unread message count"""
        count = Message.objects.filter(recipient=request.user, read=False).count()
        return Response({'unread_count': count})

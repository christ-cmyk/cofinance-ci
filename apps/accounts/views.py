from django.contrib.auth import get_user_model
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, extend_schema_view

from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    UserProfileSerializer,
    UserListSerializer,
)
from .permissions import IsAdmin

User = get_user_model()


@extend_schema_view(
    post=extend_schema(
        summary="Inscription d'un nouvel utilisateur",
        description="Crée un compte avec les informations fournies. Le rôle par défaut est CLIENT.",
        tags=["Authentification"],
    ),
)
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserProfileSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }, status=status.HTTP_201_CREATED)


@extend_schema_view(
    post=extend_schema(
        summary="Connexion utilisateur",
        description="Authentifie un utilisateur et retourne les tokens JWT.",
        tags=["Authentification"],
    ),
)
class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserProfileSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        })


@extend_schema_view(
    get=extend_schema(
        summary="Profil utilisateur",
        description="Retourne le profil de l'utilisateur connecté.",
        tags=["Authentification"],
    ),
    put=extend_schema(
        summary="Mise à jour du profil",
        description="Met à jour les informations du profil de l'utilisateur connecté.",
        tags=["Authentification"],
    ),
    patch=extend_schema(
        summary="Mise à jour partielle du profil",
        description="Met à jour partiellement le profil de l'utilisateur connecté.",
        tags=["Authentification"],
    ),
)
class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


@extend_schema_view(
    get=extend_schema(
        summary="Liste des utilisateurs (admin)",
        description="Retourne la liste de tous les utilisateurs. Accès réservé aux administrateurs.",
        tags=["Administration"],
    ),
)
class UserListView(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserListSerializer
    permission_classes = [IsAuthenticated, IsAdmin]

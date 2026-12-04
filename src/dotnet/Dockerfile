# Fernhollow Assist API, .NET edition. Build context is the repository root (like src/api/Dockerfile),
# so the image can include the shared chat page (src/api/app/static) and the sample data.
#   docker build -f src/dotnet/Dockerfile -t fernhollow-api-dotnet .
FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src

# Restore first, so the package layer is cached until a project file changes.
COPY src/dotnet/global.json src/dotnet/Directory.Build.props src/dotnet/Directory.Packages.props src/dotnet/
COPY src/dotnet/Fernhollow.Core/Fernhollow.Core.csproj src/dotnet/Fernhollow.Core/
COPY src/dotnet/Fernhollow.Api/Fernhollow.Api.csproj src/dotnet/Fernhollow.Api/
RUN dotnet restore src/dotnet/Fernhollow.Api/Fernhollow.Api.csproj

COPY src/dotnet/Fernhollow.Core src/dotnet/Fernhollow.Core
COPY src/dotnet/Fernhollow.Api src/dotnet/Fernhollow.Api
COPY src/api/app/static src/api/app/static
RUN dotnet publish src/dotnet/Fernhollow.Api/Fernhollow.Api.csproj -c Release -o /app/publish --no-restore

FROM mcr.microsoft.com/dotnet/aspnet:10.0
# Port 8000, the same as the Python image, so the Container App and Bicep do not change.
ENV ASPNETCORE_HTTP_PORTS=8000 \
    DATA_DIR=/app/data/docs
WORKDIR /app
COPY --from=build /app/publish .
COPY data/docs data/docs

# Run as a non-root user.
RUN useradd --create-home --uid 10001 appuser
USER appuser

EXPOSE 8000
ENTRYPOINT ["dotnet", "Fernhollow.Api.dll"]

# Fernhollow Assist API, .NET edition. Build context is the repository root (like src/api/Dockerfile),
# so the image can include the shared chat page (src/api/app/static) and the sample data.
#   docker build -f src/dotnet/Dockerfile -t fernhollow-api-dotnet .
FROM mcr.microsoft.com/dotnet/sdk:10.0.405@sha256:20ea3ff66cb468380b277c332b64cf816a385e44179a11f43fbd9385de4b0f60 AS build
WORKDIR /src

# Restore first, so the package layer is cached until a project file changes.
COPY src/dotnet/global.json src/dotnet/nuget.config src/dotnet/Directory.Build.props src/dotnet/Directory.Packages.props src/dotnet/
COPY src/dotnet/Fernhollow.Core/Fernhollow.Core.csproj src/dotnet/Fernhollow.Core/packages.lock.json src/dotnet/Fernhollow.Core/
COPY src/dotnet/Fernhollow.Api/Fernhollow.Api.csproj src/dotnet/Fernhollow.Api/packages.lock.json src/dotnet/Fernhollow.Api/
RUN dotnet restore src/dotnet/Fernhollow.Api/Fernhollow.Api.csproj --locked-mode

COPY src/dotnet/Fernhollow.Core src/dotnet/Fernhollow.Core
COPY src/dotnet/Fernhollow.Api src/dotnet/Fernhollow.Api
COPY src/api/app/static src/api/app/static
RUN dotnet publish src/dotnet/Fernhollow.Api/Fernhollow.Api.csproj -c Release -o /app/publish --no-restore

FROM mcr.microsoft.com/dotnet/aspnet:10.0.16@sha256:482bca7e7729e4a3231f67968b91a9ae167943e8d9f1c9b3e8f4ec0216c3afeb AS runtime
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

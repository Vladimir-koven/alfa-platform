from alfa_platform.config import get_settings


def main() -> None:
    settings = get_settings()

    print(f"Application: {settings.app_name}")
    print(f"Environment: {settings.app_env}")
    print(f"Debug: {settings.debug}")


if __name__ == "__main__":
    main()

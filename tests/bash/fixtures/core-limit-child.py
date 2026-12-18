"""Report the byte limits inherited by this external child."""
import resource
soft, hard = resource.getrlimit(resource.RLIMIT_CORE)
print(f"child-core-bytes={soft},{hard}")

"""
Modern Pomodoro Timer Engine
Handles timer state machine, intervals, cycles, and callbacks.
"""

from enum import Enum
from typing import Callable, Optional


class TimerMode(Enum):
    WORK = "work"
    SHORT_BREAK = "short_break"
    LONG_BREAK = "long_break"

    @property
    def display_name(self) -> str:
        names = {
            TimerMode.WORK: "Odaklanma",
            TimerMode.SHORT_BREAK: "Kısa Mola",
            TimerMode.LONG_BREAK: "Uzun Mola",
        }
        return names.get(self, "Zamanlayıcı")


class TimerState(Enum):
    STOPPED = "stopped"
    RUNNING = "running"
    PAUSED = "paused"


class PomodoroEngine:
    def __init__(
        self,
        work_minutes: int = 25,
        short_break_minutes: int = 5,
        long_break_minutes: int = 15,
        long_break_interval: int = 4,
    ):
        self.work_duration = work_minutes * 60
        self.short_break_duration = short_break_minutes * 60
        self.long_break_duration = long_break_minutes * 60
        self.long_break_interval = max(1, long_break_interval)

        self.current_mode = TimerMode.WORK
        self.state = TimerState.STOPPED
        self.total_time = self.work_duration
        self.time_left = self.total_time

        self.completed_pomodoros = 0
        self.cycle_index = 0  # 0 to long_break_interval - 1

        self.auto_start_breaks = False
        self.auto_start_pomodoros = False

        # Callbacks
        self.on_tick: Optional[Callable[[int, float], None]] = None
        self.on_state_change: Optional[Callable[[TimerState], None]] = None
        self.on_mode_change: Optional[Callable[[TimerMode], None]] = None
        self.on_session_complete: Optional[Callable[[TimerMode, TimerMode], None]] = None

    def set_durations(
        self,
        work_minutes: int,
        short_break_minutes: int,
        long_break_minutes: int,
        long_break_interval: Optional[int] = None,
    ):
        """Update durations in minutes and reset current session if stopped."""
        self.work_duration = max(1, work_minutes) * 60
        self.short_break_duration = max(1, short_break_minutes) * 60
        self.long_break_duration = max(1, long_break_minutes) * 60
        if long_break_interval is not None:
            self.long_break_interval = max(1, long_break_interval)

        if self.state == TimerState.STOPPED:
            self.reset()

    def _get_duration_for_mode(self, mode: TimerMode) -> int:
        if mode == TimerMode.WORK:
            return self.work_duration
        elif mode == TimerMode.SHORT_BREAK:
            return self.short_break_duration
        else:
            return self.long_break_duration

    def switch_mode(self, mode: TimerMode, keep_running: bool = False):
        """Switch to another mode explicitly."""
        self.current_mode = mode
        self.total_time = self._get_duration_for_mode(mode)
        self.time_left = self.total_time

        if not keep_running:
            self._set_state(TimerState.STOPPED)

        if self.on_mode_change:
            self.on_mode_change(self.current_mode)
        self._notify_tick()

    def start(self):
        """Start or resume the timer."""
        if self.state != TimerState.RUNNING:
            self._set_state(TimerState.RUNNING)

    def pause(self):
        """Pause the timer."""
        if self.state == TimerState.RUNNING:
            self._set_state(TimerState.PAUSED)

    def toggle(self):
        """Toggle between start and pause."""
        if self.state == TimerState.RUNNING:
            self.pause()
        else:
            self.start()

    def reset(self):
        """Reset the timer for the current mode."""
        self._set_state(TimerState.STOPPED)
        self.total_time = self._get_duration_for_mode(self.current_mode)
        self.time_left = self.total_time
        self._notify_tick()

    def skip(self):
        """Skip current session and advance to the next mode."""
        prev_mode = self.current_mode
        next_mode = self._determine_next_mode()
        self.switch_mode(next_mode, keep_running=False)
        return prev_mode, next_mode

    def tick(self) -> bool:
        """
        Decrements one second if running.
        Returns True if the session just finished, False otherwise.
        """
        if self.state != TimerState.RUNNING:
            return False

        if self.time_left > 0:
            self.time_left -= 1
            self._notify_tick()

        if self.time_left <= 0:
            completed_mode = self.current_mode
            self._handle_completion()
            return True

        return False

    def _handle_completion(self):
        """Triggered when countdown reaches 0."""
        prev_mode = self.current_mode

        if prev_mode == TimerMode.WORK:
            self.completed_pomodoros += 1
            self.cycle_index = (self.cycle_index + 1) % self.long_break_interval

        next_mode = self._determine_next_mode()
        should_auto_start = (
            self.auto_start_breaks
            if next_mode in (TimerMode.SHORT_BREAK, TimerMode.LONG_BREAK)
            else self.auto_start_pomodoros
        )

        self.current_mode = next_mode
        self.total_time = self._get_duration_for_mode(next_mode)
        self.time_left = self.total_time

        if should_auto_start:
            self._set_state(TimerState.RUNNING)
        else:
            self._set_state(TimerState.STOPPED)

        if self.on_session_complete:
            self.on_session_complete(prev_mode, next_mode)
        if self.on_mode_change:
            self.on_mode_change(self.current_mode)
        self._notify_tick()

    def _determine_next_mode(self) -> TimerMode:
        """Determines the next mode based on Pomodoro cycle."""
        if self.current_mode == TimerMode.WORK:
            # If we just reached the long break interval threshold
            if self.cycle_index == 0 and self.completed_pomodoros > 0:
                return TimerMode.LONG_BREAK
            return TimerMode.SHORT_BREAK
        else:
            return TimerMode.WORK

    def _set_state(self, new_state: TimerState):
        if self.state != new_state:
            self.state = new_state
            if self.on_state_change:
                self.on_state_change(new_state)

    def _notify_tick(self):
        if self.on_tick:
            self.on_tick(self.time_left, self.get_progress())

    def get_progress(self) -> float:
        """Returns elapsed progress as a float between 0.0 and 1.0."""
        if self.total_time <= 0:
            return 0.0
        elapsed = self.total_time - self.time_left
        return min(1.0, max(0.0, elapsed / self.total_time))

    def get_remaining_progress(self) -> float:
        """Returns remaining progress as a float between 0.0 and 1.0."""
        if self.total_time <= 0:
            return 0.0
        return min(1.0, max(0.0, self.time_left / self.total_time))

    def get_formatted_time(self) -> str:
        """Format current time as MM:SS."""
        minutes = self.time_left // 60
        seconds = self.time_left % 60
        return f"{minutes:02d}:{seconds:02d}"

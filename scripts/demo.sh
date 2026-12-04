#!/usr/bin/env bash
set -u

script_path=${BASH_SOURCE[0]}
[[ $script_path == */* ]] || script_path=./$script_path
CDPATH= cd -- "${script_path%/*}/.." || exit 1

image=kata-tests:demo
docker_cmd=(docker)

if ! command -v docker >/dev/null 2>&1; then
    printf 'Docker is not installed or is not on PATH.\n' >&2
    exit 1
fi

if ! docker info >/dev/null 2>&1; then
    printf 'Cannot access the Docker daemon. Make sure Docker is running.\n' >&2
    if command -v sudo >/dev/null 2>&1; then
        printf 'Try Docker with sudo for this demo? [y/N] '
        if IFS= read -r answer && [[ $answer == [yY] || $answer == [yY][eE][sS] ]]; then
            docker_cmd=(sudo docker)
            if ! "${docker_cmd[@]}" info >/dev/null; then
                printf 'Docker daemon access still failed.\n' >&2
                exit 1
            fi
        else
            exit 1
        fi
    else
        printf 'Use an account with access to the Docker daemon and retry.\n' >&2
        exit 1
    fi
fi

run_command() {
    local status
    print_command "$@"
    "$@" </dev/null
    status=$?
    printf 'Exit code: %d\n' "$status"
    return "$status"
}

print_command() {
    printf '\n$'
    printf ' %q' "$@"
    printf '\n'
}

build_image() {
    printf '\nBuild the demo image from this checkout. Expected: exit 0.\n'
    run_command "${docker_cmd[@]}" build -t "$image" .
}

ensure_image() {
    if ! "${docker_cmd[@]}" image inspect "$image" >/dev/null 2>&1; then
        printf '\nNo local %s image found; building it first.\n' "$image"
        build_image
    fi
}

run_mission() {
    local output status
    local -a command
    ensure_image || return
    command=("${docker_cmd[@]}" run --rm --network none "$image" python mars_rover.py "$@")
    print_command "${command[@]}"
    # Keep stdout for the grid without merging stderr or discarding trailing newlines.
    output=$("${command[@]}" </dev/null; status=$?; printf '.'; exit "$status")
    status=$?
    output=${output%.}
    printf '%s' "$output"
    printf 'Exit code: %d\n' "$status"
    if ((status == 0)); then
        show_grid "${output%$'\n'}" "$@"
    fi
    return "$status"
}

grid_number() {
    # Limit only the drawing, never the coordinates passed to the CLI.
    [[ $1 =~ ^([+-]?)0*([0-9]{1,6})$ ]] || return 1
    printf '%d' "$(( ${BASH_REMATCH[1]}10#${BASH_REMATCH[2]} ))"
}

# Color is purely presentational; redirected output stays plain ASCII.
use_color=0
if [[ -t 1 && ${TERM:-dumb} != dumb && ! ${NO_COLOR+x} ]]; then
    use_color=1
fi

print_legend() {
    printf '\nCommands: F = forward | L = turn left 90 degrees | R = turn right 90 degrees\n'
    printf 'Heading: N = north | E = east | S = south | W = west\n'
    printf 'Map: ^ > v < = rover heading | # = obstacle | S = start | . = empty\n'
}

heading_symbol() {
    case "$1" in
        N) printf '^' ;;
        E) printf '>' ;;
        S) printf 'v' ;;
        W) printf '<' ;;
    esac
}

print_cell() {
    local cell=$1 width=$2 color=''
    if ((use_color)); then
        case "$cell" in
            '^'|'>'|'v'|'<') color=32 ;;
            '#') color=31 ;;
            S) color=36 ;;
        esac
    fi
    if [[ -n $color ]]; then
        printf '\033[%sm%*s\033[0m' "$color" "$width" "$cell"
    else
        printf '%*s' "$width" "$cell"
    fi
}

# show_grid supplies a shared viewport and obstacle array through Bash's
# local-variable scope. Drawing never computes or changes rover movement.
render_grid() {
    local title=$1 rover_x=$2 rover_y=$3 rover_heading=$4
    local row col cell arrow
    arrow=$(heading_symbol "$rover_heading")
    printf '\n%s | Position: (%s, %s) | Heading: %s\n' \
        "$title" "$rover_x" "$rover_y" "$rover_heading"
    printf '%*s |' "$width" 'Y\X'
    for ((col = min_x; col <= max_x; col++)); do
        printf '%*d' "$width" "$col"
    done
    printf '\n'
    for ((row = max_y; row >= min_y; row--)); do
        printf '%*d |' "$width" "$row"
        for ((col = min_x; col <= max_x; col++)); do
            cell=.
            if [[ $col,$row == "$rover_x,$rover_y" ]]; then
                cell=$arrow
            elif [[ $col,$row == "$start_x,$start_y" ]]; then
                cell=S
            elif [[ ${obstacles[$col,$row]:-} ]]; then
                cell='#'
            fi
            print_cell "$cell" "$width"
        done
        printf '\n'
    done
}

show_grid() {
    local result=$1 final_x final_y heading start_x='' start_y='' initial_heading=''
    local x y label sequence='' min_x max_x min_y max_y width
    local -A obstacles=()
    local final_pattern='^Final position: \((-?[0-9]+), (-?[0-9]+)\); orientation: ([NESW])$'
    shift

    if [[ ! $result =~ $final_pattern ]]; then
        printf 'Grid not shown: no recognized final-state output.\n'
        return 0
    fi
    final_x=${BASH_REMATCH[1]} final_y=${BASH_REMATCH[2]} heading=${BASH_REMATCH[3]}
    if ! final_x=$(grid_number "$final_x") || ! final_y=$(grid_number "$final_y"); then
        printf 'Grid not shown: final coordinates are outside the display range.\n'
        return 0
    fi
    min_x=$final_x max_x=$final_x min_y=$final_y max_y=$final_y

    while (($#)); do
        case "$1" in
            --position|--obstacle)
                if (($# < 3)) || ! x=$(grid_number "$2") || ! y=$(grid_number "$3"); then
                    printf 'Grid not shown: an input coordinate is outside the display range.\n'
                    return 0
                fi
                if [[ $1 == --position ]]; then
                    start_x=$x start_y=$y
                else
                    obstacles[$x,$y]=1
                fi
                ((x < min_x)) && min_x=$x
                ((x > max_x)) && max_x=$x
                ((y < min_y)) && min_y=$y
                ((y > max_y)) && max_y=$y
                shift 3
                ;;
            --orientation) initial_heading=${2:-}; shift 2 ;;
            --orientation=*) initial_heading=${1#*=}; shift ;;
            --commands) sequence=${2:-}; shift 2 ;;
            --commands=*) sequence=${1#*=}; shift ;;
            *) shift ;;
        esac
    done

    if [[ -z $start_x || -z $start_y || ! $initial_heading =~ ^[NESW]$ ]]; then
        printf 'Grid not shown: initial state could not be displayed.\n'
        return 0
    fi
    if ((max_x - min_x > 10 || max_y - min_y > 10)); then
        printf 'Grid not shown: the mission spans more than 11 cells on an axis.\n'
        printf 'Initial: (%s, %s), heading %s | Final: (%s, %s), heading %s\n' \
            "$start_x" "$start_y" "$initial_heading" "$final_x" "$final_y" "$heading"
        return 0
    fi
    # Add a one-cell margin where it fits, without exceeding 11 cells per axis.
    if ((max_x - min_x <= 8)); then
        min_x=$((min_x - 1)); max_x=$((max_x + 1))
    fi
    if ((max_y - min_y <= 8)); then
        min_y=$((min_y - 1)); max_y=$((max_y + 1))
    fi
    width=4
    for label in "$min_x" "$max_x" "$min_y" "$max_y"; do
        ((${#label} >= width)) && width=$((${#label} + 1))
    done
    printf '\nMission visualization (north is up)\n'
    printf 'Command sequence: %s\n' "$sequence"
    render_grid 'INITIAL STATE (input)' "$start_x" "$start_y" "$initial_heading"
    render_grid 'FINAL STATE (actual CLI result)' "$final_x" "$final_y" "$heading"
    print_legend
    printf 'Both grids use the same viewport; they show states, not a simulated route.\n'
}

prompt() {
    printf '%s' "$1"
    IFS= read -r "$2"
}

custom_mission() {
    local x y orientation sequence obstacle_count i ox oy
    local -a mission_args

    printf '\nEnter a mission. The rover CLI validates the inputs and reports the result or diagnostic.\n'
    prompt 'Initial X: ' x || return
    prompt 'Initial Y: ' y || return
    prompt 'Initial orientation (N/E/S/W): ' orientation || return
    prompt 'Command sequence (F/L/R): ' sequence || return
    while true; do
        prompt 'Number of obstacles: ' obstacle_count || return
        # The count controls the prompts; it is not a rover CLI argument.
        if [[ $obstacle_count =~ ^[0-9]+$ ]]; then
            obstacle_count=${obstacle_count#"${obstacle_count%%[!0]*}"}
            obstacle_count=${obstacle_count:-0}
            if [[ $((10#$obstacle_count)) == "$obstacle_count" ]]; then
                break
            fi
        fi
        printf 'Enter a non-negative integer for the obstacle count.\n' >&2
    done

    mission_args=(--position "$x" "$y" "--orientation=$orientation" "--commands=$sequence")
    for ((i = 0; i < obstacle_count; i++)); do
        prompt "Obstacle $((i + 1)) X: " ox || return
        prompt "Obstacle $((i + 1)) Y: " oy || return
        mission_args+=(--obstacle "$ox" "$oy")
    done
    run_mission "${mission_args[@]}"
}

show_project_overview() {
    local repo=https://github.com/milicarad03/agentic-sdlc-milica-radivojevic
    local site=https://milicarad03.github.io/agentic-sdlc-milica-radivojevic
    local overview
    IFS= read -r -d '' overview <<EOF || :

Project overview
  A local Mars Rover simulator: navigate an integer grid, avoid obstacles,
  and report the final state. Python 3.12 (standard library), Docker, pytest,
  GitHub Actions, and Sphinx/MyST.
  CLI: validates input and formats results and diagnostics.
  Mission Controller: checks the start and coordinates commands.
  Rover: tracks position and heading, computes moves, and turns.
  Map: stores obstacles in memory and answers occupancy queries.

Eight delivered stories | 29 unique acceptance scenarios | 52 pytest cases
  Core (2; Pareto-guided):
    MISSION-STORY-002  Execute Command Sequence and Receive Final State
    MISSION-STORY-004  Avoid Obstacles and Continue Processing
  Supporting (6):
    ROVER-STORY-001    Move Rover Forward
    ROVER-STORY-002    Rotate Rover 90 Degrees
    MISSION-STORY-001  Set Initial Rover Position and Orientation
    MISSION-STORY-003  Define Obstacle Positions
    MISSION-STORY-005  Receive Feedback for Invalid Input
    MISSION-STORY-006  Provide a Command Sequence

Five specialized agents
  Architecture: arc42, diagrams, and design decisions.
  Requirements: story inventory, prioritization, and acceptance scenarios.
  TDD/BDD: test existing behavior, implement gaps, and run regressions.
  CI/CD: Docker test workflow and Sphinx publishing pipeline.
  Git: issues, branches, commits, CI verification, and pull requests.

Application CI/CD
  Git commit and push → GitHub Actions → Docker build
    → Containerized pytest → Test results
  Workflow: $repo/blob/main/.github/workflows/ci.yml
  CI history: $repo/actions/workflows/ci.yml
  Post-merge Docker CI (52 passed): $repo/actions/runs/47183990740

  Genuine RED → GREEN examples (RED was local; links show GREEN CI):
  Flushed blocked-movement feedback (other PR #17 cases reused coverage or checks)
    Issue: $repo/issues/16
    PR:    $repo/pull/17
    Fix:   $repo/commit/b1e44ec947dc7e1bfac3271e601284fccf0c5685
    CI:    $repo/actions/runs/46934611518
  Occupied start rejected before dispatch
    Issue: $repo/issues/26
    PR:    $repo/pull/27
    Fix:   $repo/commit/19fbc4b0138ccd31768ffd8a8c1d66a9143a0b76
    CI:    $repo/actions/runs/46972633969
  Invalid input rejected before startup (S1: 4 RED, 15 already passing; S2: 6 RED)
    Issue: $repo/issues/30
    PR:    $repo/pull/31
    S1:    $repo/commit/cc61aad6b199cc4d627a0d9a52690af5b8a99247
    CI:    $repo/actions/runs/47162384423
    S2:    $repo/commit/ffd7f2f4b300804327515c01324e6e10ef678b19
    CI:    $repo/actions/runs/47162579774
  Coverage-only tests passed first run against existing behavior.
  Verification-only scenarios reused tests or direct checks; neither is RED.

Documentation CI/CD
  Documentation changes → GitHub Actions → Sphinx build
    → Pages artifact → GitHub Pages deployment
  Workflow:     $repo/blob/main/.github/workflows/docs-deploy.yml
  Deployment:   $repo/actions/runs/47183990770
  Live site:    $site/
  Architecture: $site/architecture/01-introduction-and-goals.html
  C4 context:   $site/architecture/03-context-and-scope.html#c4-system-context-diagram
  C4 building blocks: $site/architecture/05-building-block-view.html
  Story inventory:    $site/user-stories/README.html
  Verification:       $site/verification.html
  README:             $site/project-overview.html
  MIT license:       $repo/blob/main/LICENSE

Suggested presentation order
  1. Introduce the purpose, then show the C4 views and component boundaries.
  2. Explain the story inventory, Pareto prioritization, and agent workflow.
  3. Build the Docker image (6); show normal, blocked, and rejected missions
     (1–4), then demonstrate grid examples (7–9) and a custom mission (10).
  4. Run the tests (5) and walk through the TDD and CI/CD evidence above.
  5. Close with the live documentation, README, and MIT license.
EOF
    printf '%s' "$overview"
}

print_legend

while true; do
    printf '\nMars Rover Demo\n'
    printf '%s\n' \
        '1. Successful rover movement' \
        '2. Obstacle avoidance and continued mission execution' \
        '3. Invalid command handling' \
        '4. Occupied starting position rejection' \
        '5. Run all automated tests' \
        '6. Build the Docker image' \
        '7. Movement across zero into negative coordinates' \
        '8. Left and right rotation without changing position' \
        '9. Multiple obstacles and blocked movements' \
        '10. Custom interactive mission' \
        '11. Project overview, CI/CD and presentation resources' \
        '0. Exit'
    printf 'Choose an option: '
    if ! IFS= read -r choice; then
        printf '\n'
        exit 0
    fi

    case "$choice" in
        1)
            printf '\nMove twice on a clear grid. Expected: (0, 2), heading N; exit 0.\n'
            run_mission --position 0 0 --orientation N --commands FF
            ;;
        2)
            printf '\nSkip the blocked first move, turn east, then move.\n'
            printf 'Expected: blocked-movement diagnostic and (1, 0), heading E; exit 0.\n'
            run_mission --position 0 0 --orientation N --commands FRF --obstacle 0 1
            ;;
        3)
            printf '\nSubmit FXR. Expected: invalid command diagnostic, no mission result; exit 2.\n'
            run_mission --position 0 0 --orientation N --commands FXR
            ;;
        4)
            printf '\nStart on an obstacle. Expected: occupied-start diagnostic, no mission result; exit 1.\n'
            run_mission --position 2 3 --orientation N --commands F --obstacle 2 3
            ;;
        5)
            printf '\nRun the full pytest suite in Docker. Expected: all tests pass; exit 0.\n'
            if ensure_image; then
                run_command "${docker_cmd[@]}" run --rm "$image"
            fi
            ;;
        6) build_image ;;
        7)
            printf '\nMove west from (1, 0) through zero. Expected: (-1, 0), heading W; exit 0.\n'
            run_mission --position 1 0 --orientation W --commands FF
            ;;
        8)
            printf '\nTurn left from north. Expected: (2, 3), heading W; exit 0.\n'
            run_mission --position 2 3 --orientation N --commands L
            printf '\nTurn right from north. Expected: (2, 3), heading E; exit 0.\n'
            run_mission --position 2 3 --orientation N --commands R
            ;;
        9)
            printf '\nTry two forward moves into the north obstacle, then turn east and move twice.\n'
            printf 'Expected: two blocks at (0, 1), one at (2, 0), and (1, 0), heading E; exit 0.\n'
            run_mission --position 0 0 --orientation N --commands FFRFF \
                --obstacle 0 1 --obstacle 2 0
            ;;
        10) custom_mission ;;
        11) show_project_overview ;;
        0) exit 0 ;;
        *) printf 'Invalid choice. Enter a number from 0 to 11.\n' ;;
    esac
done

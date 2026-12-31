// Application entry point for the disposable usage binary.
mod native;

use restactd::HostBuilder;
use restactd::site_checks::{Preparation, PrepareCall, ReadRefused, Scope, SiteResult};
use serde_json::{Value, json};
use std::collections::HashMap;

type Games = HashMap<String, u32>;

fn selection(games: Games, timed: bool) -> Preparation {
    Preparation::accept(move |answer| {
        let Some(ids) = answer.value().as_array().filter(|ids| ids.len() <= 5) else {
            return false;
        };
        let mut total = 0;
        for (i, id) in ids.iter().enumerate() {
            let Some(minutes) = id.as_str().and_then(|id| games.get(id)) else {
                return false;
            };
            if ids[..i].contains(id) {
                return false;
            }
            total += minutes;
        }
        !timed || total <= 120
    })
    .max_bytes(512)
}

fn shelf(include_reserve: bool) -> Games {
    let mut games = Games::from([("kites".into(), 45), ("red-moon".into(), 90)]);
    if include_reserve {
        games.insert("night-ferry".into(), 25);
    }
    games
}

fn by_caller(call: &PrepareCall<'_>) -> Games {
    shelf(call.caller().subject.as_deref() == Some("member"))
}

fn project(value: &Value, timed: bool) -> Option<Preparation> {
    let rows = value.as_array().filter(|rows| rows.len() <= 32)?;
    let mut games = Games::new();
    let mut input = Vec::new();
    for row in rows {
        let id = row["id"].as_str()?;
        let minutes = row["minutes"].as_f64()?;
        if !(1..=32).contains(&id.len())
            || !id
                .bytes()
                .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'-')
            || !(1.0..=1440.0).contains(&minutes)
            || minutes.fract() != 0.0
            || games.insert(id.to_owned(), minutes as u32).is_some()
        {
            return None;
        }
        input.push(json!({"id": id, "minutes": minutes as u32}));
    }
    Some(selection(games, timed).input(Value::Array(input)))
}

fn live(call: &mut PrepareCall<'_>, timed: bool) -> Result<Option<Preparation>, ReadRefused> {
    Ok(project(&call.read("lineup", "games", "admin")?, timed))
}

fn club(builder: HostBuilder) -> HostBuilder {
    builder
        .register_site_prepare("club/rules:fixed", "fixed-v1", |_| Some(selection(shelf(true), false)))
        .register_site_prepare("club/rules:pick", "pick-v1", |call| {
            Some(selection(by_caller(call), false))
        })
        .register_site_prepare("club/rules:tonight", "tonight-v1", |call| {
            Some(selection(by_caller(call), true))
        })
        .register_site_prepare("club/rules:live", "live-v1", |call| live(call, false))
        .register_site_prepare("club/rules:plan", "plan-v1", |call| live(call, true))
        .register_site_prepare("club/rules:missing", "missing-v1", |_| None)
        .register_site_check(Scope::route("club/rules:failed"), "failed-v1", |_: &SiteResult<'_>| {
            Err::<bool, _>("checker-text")
        })
}

fn main() -> std::process::ExitCode {
    let builder = HostBuilder::new();
    // The isolated server and its re-executed workers both take the no-argument path.
    let builder = match std::env::args().nth(1).as_deref() {
        None => club(builder),
        Some("native") => native::with_probes(club(builder)),
        Some("ordinary-native") => native::with_probes(builder),
        _ => panic!("unexpected comparison mode"),
    };
    match restactd::run(builder) {
        Ok(()) => std::process::ExitCode::SUCCESS,
        Err(e) => e.into(),
    }
}

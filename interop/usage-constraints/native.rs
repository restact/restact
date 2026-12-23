// Optional local probe. Build as a separate binary in a disposable restactd checkout.
use restactd::{HostBuilder, NativeCtx, NativeVerbSpec, Policy, VerbKind};
use std::sync::Arc;

fn main() -> std::process::ExitCode {
    let route = match std::env::var("RESTACT_OBJECT_BINDING").as_deref() {
        Ok("implicit") => "shelf:rank",
        _ => "rules:rank",
    };
    let mut spec = NativeVerbSpec::new(VerbKind::Function, Policy::default_for("admin"));
    spec.granted_compose = true;
    spec.allowed_calls.insert(route.into());
    spec.allowed_calls.insert("club/rules:pick".into());
    let builder = HostBuilder::new().register_native_verb(
        "probe:allowed",
        spec,
        Arc::new(move |ctx: &mut NativeCtx| {
            // Observe permission without forwarding any child output.
            let result = if ctx.input().is_empty() {
                ctx.compose(route, b"[]".to_vec())
            } else {
                ctx.compose("club/rules:pick", ctx.input().to_vec())
            };
            Ok(match result {
                Ok(_) => b"true".to_vec(),
                Err(e) if e.code == "forbidden" || e.code == "invalid-selection" => b"false".to_vec(),
                Err(e) => return Err(e),
            })
        }),
    );
    // One rendezvous with the local harness, after ranking but before the
    // result is returned. EOF also releases the probe if the harness exits.
    let builder = builder.register_native_verb(
        "probe:pause",
        NativeVerbSpec::new(VerbKind::Function, Policy::default_for("admin")),
        Arc::new(|_: &mut NativeCtx| {
            println!("usage:ranking-ready");
            let mut line = String::new();
            let _ = std::io::stdin().read_line(&mut line);
            Ok(b"true".to_vec())
        }),
    );
    match restactd::run(builder) {
        Ok(()) => std::process::ExitCode::SUCCESS,
        Err(e) => e.into(),
    }
}

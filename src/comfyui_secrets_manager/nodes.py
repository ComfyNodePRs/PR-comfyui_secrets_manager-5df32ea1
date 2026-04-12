from comfy_api.v0_0_2 import io, ComfyExtension

from . import storage


class StoreSecret(io.ComfyNode):
    @classmethod
    def define_schema(cls) -> io.Schema:
        return io.Schema(
            node_id="StoreSecret",
            display_name="Store Secret",
            category="Secrets Manager",
            description="Encrypt and store a secret value by name.",
            inputs=[
                io.String.Input("name", placeholder="my-api-key"),
                io.String.Input("value", multiline=True, placeholder="Enter secret value..."),
            ],
            outputs=[],
            is_output_node=True,
        )

    @classmethod
    def execute(cls, name: str, value: str) -> io.NodeOutput:
        storage.store_secret(name, value)
        return io.NodeOutput()


class LoadSecret(io.ComfyNode):
    @classmethod
    def define_schema(cls) -> io.Schema:
        names = storage.get_secret_names()
        return io.Schema(
            node_id="LoadSecret",
            display_name="Load Secret",
            category="Secrets Manager",
            description="Load and decrypt a previously stored secret.",
            inputs=[
                io.Combo.Input("secret_name", choices=names if names else ["(none)"]),
            ],
            outputs=[
                io.String.Output("value"),
            ],
            not_idempotent=True,
        )

    @classmethod
    def execute(cls, secret_name: str) -> io.NodeOutput:
        value = storage.load_secret(secret_name)
        return io.NodeOutput(value)


class SecretsManagerExtension(ComfyExtension):
    async def get_node_list(self) -> list[type[io.ComfyNode]]:
        return [StoreSecret, LoadSecret]


def comfy_entrypoint():
    return SecretsManagerExtension()

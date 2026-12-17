"""The validation schema is also the source of the browser's slider definitions."""
from pydantic import BaseModel, ConfigDict, Field


def control(title: str, help_text: str, *, alias: str | None = None,
            default: float = .5, minimum: float = 0.):
    return Field(default, title=title, description=help_text, alias=alias,
                 ge=minimum, le=1., allow_inf_nan=False)


class Shape(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)

    height: float = control("Stature", "Relative height, including changes to overall proportions.")
    weight: float = control("Body fullness", "Distribution of body volume. This value has no unit of mass.")
    muscle: float = control("Muscularity", "Relative muscle definition and volume.")
    proportions: float = control("Proportions", "Balance between the model’s two proportion presets.")
    gender: float = control("Body form", "Blend between Anny’s masculine and feminine shape presets.")
    age: float = control("Adult age", "Blend from younger to older adult forms, independent of calendar years.",
                         default=.75, minimum=.67)
    shoulder: float = control("Shoulder spacing", "Local adjustment to the spacing of the shoulders.",
                              alias="measure-shoulder-dist-incr", minimum=-1., default=0.)
    arm_length: float = control("Upper arm length", "Local adjustment along the upper arms.",
                                alias="measure-upperarm-length-incr", minimum=-1., default=0.)
    arm_fullness: float = control("Upper arm fullness", "Local adjustment around the upper arms.",
                                  alias="measure-upperarm-circ-incr", minimum=-1., default=0.)

    @classmethod
    def controls(cls):
        props = cls.model_json_schema(by_alias=True)["properties"]
        return [dict(key=key, label=p["title"], hint=p["description"], step=.01,
                     min=p["minimum"], max=p["maximum"], default=p["default"],
                     group="local" if p["minimum"] < 0 else "body")
                for key, p in props.items()]


from pydantic import BaseModel, ConfigDict, Field, model_validator


class Package(BaseModel):
    """
    Represents one package that needs to be shipped.
    """

    model_config = ConfigDict(extra="forbid")

    id: int = Field(
        gt=0,
        description="Unique package ID",
    )

    width: float = Field(
        gt=0,
        allow_inf_nan=False,
        description="Package width",
    )

    height: float = Field(
        gt=0,
        allow_inf_nan=False,
        description="Package height",
    )

    length: float = Field(
        gt=0,
        allow_inf_nan=False,
        description="Package length",
    )

    weight: float = Field(
        ge=0,
        allow_inf_nan=False,
        description="Package weight",
    )


class PackingRequest(BaseModel):
    """
    Validates the complete package list.
    """

    packages: list[Package]

    @model_validator(mode="after")
    def validate_unique_package_ids(self):
        package_ids = [package.id for package in self.packages]

        if len(package_ids) != len(set(package_ids)):
            raise ValueError("Package IDs must be unique.")

        return self

import os
import pandas as pd
from mlProject import logger
from mlProject.entity.config_entity import DataValidationConfig


class DataValidation:
    def __init__(self, config: DataValidationConfig):
        self.config = config

    def validate_all_columns(self) -> bool:
        try:
            validation_status = True  # Assume valid until proven otherwise

            # Load dataset
            data = pd.read_csv(self.config.unzip_data_dir)

            # Schema details from YAML
            expected_schema = self.config.all_schema["COLUMNS"]

            # Check for column existence
            missing_cols = [col for col in expected_schema.keys() if col not in data.columns]
            extra_cols = [col for col in data.columns if col not in expected_schema.keys()]

            if missing_cols:
                logger.error(f"Missing columns: {missing_cols}")
                validation_status = False

            if extra_cols:
                logger.warning(f"Unexpected columns found: {extra_cols}")

            # SECOND LAYER: Check data types
            for col, expected_dtype in expected_schema.items():
                if col in data.columns:
                    actual_dtype = str(data[col].dtype)

                    # Pandas uses lowercase dtypes like 'float64' or 'int64'
                    if actual_dtype != expected_dtype:
                        logger.error(f"Column '{col}' has wrong dtype. Expected {expected_dtype}, got {actual_dtype}")
                        validation_status = False

            # Write final validation result
            with open(self.config.STATUS_FILE, 'w') as f:
                f.write(f"Validation status: {validation_status}\n")

            logger.info(f"Data validation completed. Status: {validation_status}")
            return validation_status

        except Exception as e:
            logger.exception("Error during data validation")
            raise e


from flask import Flask, jsonify, request
from flask_cors import CORS
from pathlib import Path

from services.data_service import (
    get_dataset_info,
    get_countries,
    get_preview,
    get_renewable_rankings,
    get_country_history,
    get_country_comparison,
    get_electricity_mix
)
app = Flask(__name__)

CORS(app, origins=["http://localhost:5173"])

DATA_FILE = (
    Path(__file__).resolve().parent
    / "data"
    / "owid_energy.csv"
)


@app.route("/")
def home():
    return jsonify({
        "message": "Global Energy Explorer API",
        "status": "running"
    })


@app.route("/api/health")
def health():
    return jsonify({
        "status": "healthy"
    })


@app.route("/api/data-status")
def data_status():
    return jsonify({
        "dataset_available": DATA_FILE.exists(),
        "dataset": "Our World in Data - Energy"
    })


@app.route("/api/columns")
def columns():
    try:
        return jsonify(get_dataset_info())

    except FileNotFoundError as error:
        return jsonify({"error": str(error)}), 503

    except Exception:
        app.logger.exception("Unable to inspect dataset")
        return jsonify({"error": "Unable to inspect dataset."}), 500


@app.route("/api/preview")
def preview():
    try:
        return jsonify({
            "data": get_preview()
        })

    except FileNotFoundError as error:
        return jsonify({"error": str(error)}), 503

    except Exception:
        app.logger.exception("Unable to load preview")
        return jsonify({"error": "Unable to load preview."}), 500


@app.route("/api/countries")
def countries():
    try:
        country_list = get_countries()

        return jsonify({
            "total_countries": len(country_list),
            "countries": country_list
        })

    except FileNotFoundError as error:
        return jsonify({"error": str(error)}), 503

    except Exception:
        app.logger.exception("Unable to load countries")
        return jsonify({"error": "Unable to load countries."}), 500


@app.route("/api/renewable-rankings")
def renewable_rankings():
    try:
        year = request.args.get("year", type=int)
        limit = request.args.get("limit", default=10, type=int)

        if limit < 1 or limit > 100:
            return jsonify({
                "error": "Limit must be between 1 and 100."
            }), 400

        result = get_renewable_rankings(
            year=year,
            limit=limit
        )

        return jsonify(result)

    except FileNotFoundError as error:
        return jsonify({"error": str(error)}), 503

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception:
        app.logger.exception("Renewable ranking failed")
        return jsonify({
            "error": "Unable to calculate renewable rankings."
        }), 500


@app.route("/api/country-history")
def country_history():
    country = request.args.get("country")

    if not country:
        return jsonify({
            "error": "Please provide a country name."
        }), 400

    try:
        result = get_country_history(country)
        return jsonify(result)

    except ValueError as error:
        return jsonify({"error": str(error)}), 404

    except FileNotFoundError as error:
        return jsonify({"error": str(error)}), 503

    except Exception:
        app.logger.exception("Country history failed")
        return jsonify({
            "error": "Unable to load country history."
        }), 500


@app.route("/api/country-comparison")
def country_comparison():
    country1 = request.args.get("country1")
    country2 = request.args.get("country2")

    if not country1 or not country2:
        return jsonify({
            "error": "Please provide two country names."
        }), 400

    if country1.strip().casefold() == country2.strip().casefold():
        return jsonify({
            "error": "Please select two different countries."
        }), 400

    try:
        result = get_country_comparison(country1, country2)
        return jsonify(result)

    except ValueError as error:
        return jsonify({"error": str(error)}), 404

    except FileNotFoundError as error:
        return jsonify({"error": str(error)}), 503

    except Exception:
        app.logger.exception("Country comparison failed")
        return jsonify({
            "error": "Unable to compare countries."
        }), 500
@app.route("/api/electricity-mix")
def electricity_mix():

    country = request.args.get("country")

    if not country:
        return jsonify({
            "error": "Please provide a country name."
        }), 400

    try:
        result = get_electricity_mix(country)
        return jsonify(result)

    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 404

    except FileNotFoundError as error:
        return jsonify({
            "error": str(error)
        }), 503

    except Exception:
        app.logger.exception("Electricity mix failed")

        return jsonify({
            "error": "Unable to load electricity mix."
        }), 500

if __name__ == "__main__":
    app.run(
        debug=True,
        port=5000
    )
